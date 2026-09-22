import math

import pytest
import torch
from omegaconf import OmegaConf

from bpinn.autodiff import derivative
from bpinn.data import CASES
from bpinn.models import MODELS, build_model
from bpinn.training.trainer import compute_loss, train

TERMS = [{"name": "toy_ode", "weight": 1.0}, {"name": "toy_ic", "weight": 1.0}]


def toy_case():
    return OmegaConf.create(
        {
            "name": "toy_sin",
            "t_min": 0.0,
            "t_max": 2 * math.pi,
            "n_col": 50,
            "n_eval": 200,
        }
    )


def small_mlp():
    return MODELS.get("mlp")(in_dim=1, out_dim=1, width=16, depth=2, activation="tanh")


def test_derivative_matches_cos():
    t = torch.linspace(0, 2 * math.pi, 100).reshape(-1, 1).requires_grad_(True)
    assert (derivative(torch.sin(t), t) - torch.cos(t)).abs().max() < 1e-5


def test_mlp_shape_and_param_count():
    net = MODELS.get("mlp")(in_dim=1, out_dim=1, width=32, depth=3, activation="tanh")
    assert net(torch.randn(10, 1)).shape == (10, 1)
    assert sum(p.numel() for p in net.parameters()) == 2209


def test_mlp_rejects_bad_settings():
    with pytest.raises(ValueError):
        MODELS.get("mlp")(in_dim=1, out_dim=1, width=8, depth=0, activation="tanh")
    with pytest.raises(ValueError):
        MODELS.get("mlp")(in_dim=1, out_dim=1, width=8, depth=2, activation="sine")


def test_build_model_catches_config_typo():
    cfg = OmegaConf.create(
        {
            "name": "mlp",
            "in_dim": 1,
            "out_dim": 1,
            "widht": 8,
            "depth": 2,
            "activation": "tanh",
        }
    )
    with pytest.raises(TypeError):
        build_model(cfg)


def test_toy_batch():
    batch = CASES.get("toy_sin")(toy_case(), torch.device("cpu"))
    assert batch["t_col"].shape == (50, 1) and batch["t_col"].requires_grad
    assert batch["t0"].item() == 0.0 and batch["y0"].item() == 0.0


def test_compute_loss_validation():
    batch = CASES.get("toy_sin")(toy_case(), torch.device("cpu"))
    net = small_mlp()
    with pytest.raises(ValueError):
        compute_loss(net, batch, [], None)
    with pytest.raises(ValueError):
        compute_loss(net, batch, [{"name": "toy_ode", "weight": -1.0}], None)
    total, parts = compute_loss(net, batch, TERMS, None)
    assert set(parts) == {"toy_ode", "toy_ic"}
    # parts are unweighted; with both weights = 1 they add up to the total
    assert abs(total.item() - sum(parts.values())) < 1e-6


def test_train_lowers_loss_and_counts_steps_across_stages():
    torch.manual_seed(0)
    batch = CASES.get("toy_sin")(toy_case(), torch.device("cpu"))
    net = small_mlp()
    stages = [
        {"name": "adam", "iters": 300, "lr": 1e-3},
        {"name": "lbfgs", "iters": 5, "max_iter": 20}
    ]
    history = train(net, batch, TERMS, stages, None, log_every=100)
    assert [r["step"] for r in history] == [0, 100, 200, 300]
    assert history[-1]["total"] < history[0]["total"]
