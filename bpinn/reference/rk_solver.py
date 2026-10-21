"""Classical reference solver for the 2n peakon ODEs (Milestone 9).

Integrates the SAME right-hand side the PINN is trained against
(bpinn.physics.peakons.peakon_rhs, or its periodic version) with scipy's
high-order Runge-Kutta DOP853 at tight tolerances. The paper used Matlab's ode45
(RK45 at default tolerances); DOP853 at 1e-10 is far more accurate, so any
disagreement with the paper's tables comes from the approximation, not the solver.

numpy/scipy on the outside, torch only inside the RHS call.
"""

from dataclasses import dataclass

import numpy as np
import torch
from scipy.integrate import solve_ivp

from bpinn.physics.peakons import hamiltonian, peakon_rhs, total_momentum
from bpinn.physics.periodic import periodic_hamiltonian, periodic_peakon_rhs


@dataclass
class PeakonTrajectory:
    """Solution of the peakon ODEs at the requested times.

    t: (T,), q and p: (T, n), all numpy float64.
    """

    t: np.ndarray
    q: np.ndarray
    p: np.ndarray
    b: float
    period: float | None
    nfev: int
    success: bool
    message: str

    def invariants(self):
        """Total momentum and Hamiltonian at every saved time, each (T,)."""
        q, p = torch.from_numpy(self.q), torch.from_numpy(self.p)
        if self.period is None:
            H = hamiltonian(q, p)
        else:
            H = periodic_hamiltonian(q, p, self.period)
        return total_momentum(p).numpy(), H.numpy()

    def invariant_drift(self):
        """Largest relative change from t[0] of sum(p) (any b) and H (only conserved at b=2)."""
        P, H = self.invariants()
        return {
            "momentum": float(np.max(np.abs(P - P[0])) / abs(P[0])),
            "hamiltonian": float(np.max(np.abs(H - H[0])) / abs(H[0])),
        }


def _as_numpy(x):
    if isinstance(x, torch.Tensor):
        x = x.detach().cpu().numpy()
    return np.asarray(x, dtype=np.float64)


def solve_peakons(q0, p0, t_eval, b=2.0, period=None,
                  method="DOP853", rtol=1e-10, atol=1e-12):
    """Integrate the 2n peakon ODEs from (q0, p0) and return them at the times t_eval.

    q0, p0: (n,) array-likes or tensors. t_eval: increasing times, t_eval[0] = start.
    period: None for the real line, a > 0 for peakons on a circle of length a.
    """
    q0, p0, t_eval = _as_numpy(q0), _as_numpy(p0), _as_numpy(t_eval)
    n = q0.shape[0]

    def rhs(t, y):
        q = torch.from_numpy(y[:n])
        p = torch.from_numpy(y[n:])
        if period is None:
            q_dot, p_dot = peakon_rhs(q, p, b)
        else:
            q_dot, p_dot = periodic_peakon_rhs(q, p, period, b)
        return np.concatenate([q_dot.numpy(), p_dot.numpy()])

    sol = solve_ivp(rhs, (t_eval[0], t_eval[-1]), np.concatenate([q0, p0]),
                    method=method, t_eval=t_eval, rtol=rtol, atol=atol)
    return PeakonTrajectory(
        t=sol.t, q=sol.y[:n].T.copy(), p=sol.y[n:].T.copy(), b=b, period=period,
        nfev=int(sol.nfev), success=bool(sol.success), message=str(sol.message),
    )
