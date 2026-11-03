r"""Analytic test fields $u(x, t)$ as callables (x, t) -> u on (n, 1) tensors.

Used to evaluate the field-PINN loss on known fields instead of on a network.
"""

import numpy as np
import torch

from bpinn.registry import Registry

# name -> factory(**params) -> callable field (x, t) -> u, used by the field scan
FIELDS = Registry("field")


@FIELDS.register("peakon_field")
def peakon_field(c, eps, q0=0.0, p0=1.0):
    r"""Smoothed travelling peakon $u_{c,\varepsilon}(x,t)=p_0\exp(-\sqrt{(x-q_0-ct)^2+\varepsilon^2}+\varepsilon)$.

    eps = 0 gives the exact kink $p_0 e^{-|x-q_0-ct|}$, written with abs (the gradient of
    sqrt(d**2) is NaN at d = 0).
    """
    def u(x, t):
        d = x - q0 - c * t
        if eps == 0:
            return p0 * torch.exp(-d.abs())
        return p0 * torch.exp(-torch.sqrt(d**2 + eps**2) + eps)

    return u


@FIELDS.register("gaussian_field")
def gaussian_field():
    r"""$u(x,t)=e^{-(x-t)^2}$, not a Camassa-Holm solution (negative control)."""
    return lambda x, t: torch.exp(-((x - t) ** 2))


@FIELDS.register("peakon_sum_field")
def peakon_sum_field(times, q, p):
    r"""The peakon sum $u(x,t)=\sum_j p_j(t)e^{-|x-q_j(t)|}$ from snapshots q, p of shape
    (len(times), n) (e.g. the RK reference). A call at time t uses the snapshot at the nearest
    time in times; meant for evaluation at those times."""
    from bpinn.physics.peakons import u_from_peakons

    times = np.asarray(times, dtype=float)
    q, p = torch.as_tensor(np.asarray(q)), torch.as_tensor(np.asarray(p))

    def u(x, t):
        k = int(np.argmin(np.abs(times - float(t.reshape(-1)[0]))))
        qk, pk = q[k].to(x.dtype).to(x.device), p[k].to(x.dtype).to(x.device)
        return u_from_peakons(x[:, 0], qk, pk).unsqueeze(1)

    return u


def peakon_reference_field(q0, p0, b=2.0):
    r"""The exact multipeakon solution $u(x,t)=\sum_i p_i(t)e^{-|x-q_i(t)|}$ from $(q_0, p_0)$,
    with $q_i, p_i$ from the RK reference solver at every distinct time of the input. Within a
    call, q and p are linear in t around each point's own time (slope from the peakon ODEs), so
    the value and $u_t$ by autograd are exact at every point."""
    from bpinn.physics.peakons import peakon_rhs
    from bpinn.reference.rk_solver import solve_peakons

    q0, p0 = np.asarray(q0, dtype=float), np.asarray(p0, dtype=float)

    def u(x, t):
        tk = t.detach()
        times, inverse = np.unique(tk.double().cpu().numpy().reshape(-1), return_inverse=True)
        inverse = inverse.reshape(-1)
        if times[0] > 0.0:  # the solver starts at t_eval[0], which must be t = 0
            times, inverse = np.concatenate([[0.0], times]), inverse + 1
        if len(times) == 1:
            q, p = q0[None, :], p0[None, :]
        else:
            ref = solve_peakons(q0, p0, times, b=b)
            if not ref.success:
                raise RuntimeError(f"reference solver failed: {ref.message}")
            q, p = ref.q, ref.p
        q = torch.from_numpy(q[inverse]).to(dtype=x.dtype, device=x.device)
        p = torch.from_numpy(p[inverse]).to(dtype=x.dtype, device=x.device)
        q_dot, p_dot = peakon_rhs(q, p, b)
        qt, pt = q + q_dot * (t - tk), p + p_dot * (t - tk)
        return (pt * torch.exp(-(x - qt).abs())).sum(1, keepdim=True)

    return u


class FieldNetwork(torch.nn.Module):
    """A field (x, t) -> u in the place of a field-PINN network: forward takes the normalised
    inputs ((x - x_shift) / x_scale, t / t_max) of the case batch, so evaluators and measures that
    expect a network run on it unchanged (with soft IC, i.e. batch hard_ic false)."""

    def __init__(self, field, batch):
        super().__init__()
        self.field = field
        self.x_shift, self.x_scale, self.t_max = batch["x_shift"], batch["x_scale"], batch["t_max"]
        device = batch["x_ic"].device
        # no weights; one fixed parameter carries the dtype and device that callers read from it
        self.anchor = torch.nn.Parameter(torch.zeros(1, dtype=torch.get_default_dtype(), device=device),
                                         requires_grad=False)

    def forward(self, inputs):
        x = inputs[:, :1] * self.x_scale + self.x_shift
        t = inputs[:, 1:] * self.t_max
        return self.field(x, t)


def reference_network(case_cfg, device):
    """(network, case config, batch) of the exact solution of a peakon_field case: the case's RK
    reference as a FieldNetwork, on the case with hard_ic false and field_rep u (the field is u
    itself)."""
    from omegaconf import OmegaConf

    from bpinn.data.peakon_field import peakon_field_case

    cfg = OmegaConf.merge(case_cfg, {"hard_ic": False, "field_rep": "u"})
    batch = peakon_field_case(cfg, device)
    field = peakon_reference_field(list(cfg.q0), list(cfg.p0), float(cfg.b))
    return FieldNetwork(field, batch), cfg, batch
