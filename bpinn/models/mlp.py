import math

import torch
from torch import nn
from torch.utils.checkpoint import checkpoint_sequential

from bpinn.models.registry import MODELS

ACTIVATIONS = {"tanh": nn.Tanh, "relu": nn.ReLU}


@MODELS.register("mlp")
class MLP(nn.Module):
    """A Multilayer Perceptron (MLP) is the most basic neural
    network which consists of hidden layers, followed by activation
    which have width
    number of neurons in each layer

    checkpoint_segments > 0: with autograd on, the forward pass runs as that many checkpointed
    segments (torch.utils.checkpoint.checkpoint_sequential): activations inside a segment are
    recomputed in the backward pass instead of kept. Same outputs and gradients, less memory."""

    def __init__(self, in_dim, out_dim, width, depth, activation, checkpoint_segments=0):
        super().__init__()
        if activation not in ACTIVATIONS:
            raise ValueError(
                f"{activation} is not available, try from {sorted(ACTIVATIONS.keys())}"
            )

        if depth < 1:
            raise ValueError(f"Layer count {depth} is too low. Try depth >= 1")

        act = ACTIVATIONS[activation]
        layers = []
        layers.append(nn.Linear(in_dim, width))
        layers.append(act())
        for _ in range(depth - 1):
            layers.append(nn.Linear(width, width))
            layers.append(act())

        layers.append(nn.Linear(width, out_dim))
        self.net = nn.Sequential(*layers)
        self.checkpoint_segments = int(checkpoint_segments)

        # Xavier-normal weights, zero biases (standard for tanh nets)
        for m in self.modules():
            if isinstance(m, nn.Linear):
                nn.init.xavier_normal_(m.weight)
                nn.init.zeros_(m.bias)

    def forward(self, x):
        if self.checkpoint_segments > 0 and torch.is_grad_enabled():
            return checkpoint_sequential(self.net, self.checkpoint_segments, x, use_reentrant=False)
        return self.net(x)


@MODELS.register("mlp_kink")
class KinkMLP(nn.Module):
    r"""The MLP above plus K smooth kink units on its last hidden features z:
    $s_k=\sqrt{h_k^2+\beta_k^2}-\beta_k$, $h_k=w_k^\top z+c_k$, $\beta_k=\mathrm{softplus}(\rho_k)+\beta_{min}$,
    $u=a^\top z+d+b^\top s$ (a, d: the MLP's last layer). The kinks lie along the learned curves
    $h_k=0$; for $\beta>0$ every derivative is finite ($\partial s/\partial h=0$ at h = 0).

    The MLP (self.net, the same module and initialisation, drawn first, as MLP with the same seed)
    is followed by w, c (self.kink: Xavier-normal weights, zero biases, like the MLP's layers), b
    (self.kink_out, no bias, zero: at initialisation the model equals the MLP) and rho (all
    $\beta_k$ = kink_beta_init). checkpoint_segments as in MLP, applied to the hidden layers."""

    def __init__(self, in_dim, out_dim, width, depth, activation, kink_units=8, kink_beta_init=0.3,
                 kink_beta_min=1e-3, checkpoint_segments=0):
        super().__init__()
        if kink_units < 1:
            raise ValueError(f"kink_units must be >= 1, not {kink_units}")
        if not kink_beta_init > kink_beta_min > 0:
            raise ValueError(f"need kink_beta_init > kink_beta_min > 0 (got {kink_beta_init}, {kink_beta_min})")
        self.net = MLP(in_dim, out_dim, width, depth, activation).net
        self.kink = nn.Linear(width, kink_units)
        nn.init.xavier_normal_(self.kink.weight)
        nn.init.zeros_(self.kink.bias)
        self.kink_out = nn.Linear(kink_units, out_dim, bias=False)
        nn.init.zeros_(self.kink_out.weight)
        rho = math.log(math.expm1(kink_beta_init - kink_beta_min))   # softplus(rho) = beta_init - beta_min
        self.rho = nn.Parameter(torch.full((kink_units,), rho))
        self.beta_min = float(kink_beta_min)
        self.checkpoint_segments = int(checkpoint_segments)

    @property
    def beta(self):
        return nn.functional.softplus(self.rho) + self.beta_min

    def kinks(self, h):
        """s = sqrt(h^2 + beta^2) - beta of the pre-activations h (..., K)."""
        beta = self.beta
        return torch.sqrt(h * h + beta * beta) - beta

    def forward(self, x):
        hidden = self.net[:-1]
        if self.checkpoint_segments > 0 and torch.is_grad_enabled():
            z = checkpoint_sequential(hidden, self.checkpoint_segments, x, use_reentrant=False)
        else:
            z = hidden(x)
        return self.net[-1](z) + self.kink_out(self.kinks(self.kink(z)))

    def final_meta(self):
        """Extra meta.json entries at the end of training: kink_beta_final (the K values of beta)."""
        return {"kink_beta_final": self.beta.detach().to(torch.float64).cpu().tolist()}
