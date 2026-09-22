import pytest

from bpinn.registry import Registry


def test_register_and_get():
    r = Registry("thing")

    @r.register("square")
    def square(x):
        return x * x

    assert square(3) == 9  # decorator returns the function unchanged
    assert r.get("square")(4) == 16
    assert r.names() == ["square"]


def test_unknown_name_lists_available():
    r = Registry("thing")
    r.add("a", 1)
    with pytest.raises(KeyError, match="Available"):
        r.get("b")


def test_duplicate_name_rejected():
    r = Registry("thing")
    r.add("a", 1)
    with pytest.raises(KeyError):
        r.add("a", 2)


def test_all_components_registered():
    from bpinn.data import CASES, EVALUATORS
    from bpinn.losses import LOSSES
    from bpinn.models import MODELS
    from bpinn.optim import OPTIMIZERS

    assert "mlp" in MODELS.names()
    assert {"toy_ode", "toy_ic"} <= set(LOSSES.names())
    assert {"adam", "lbfgs"} <= set(OPTIMIZERS.names())
    assert "toy_sin" in CASES.names()
    assert "toy_sin" in EVALUATORS.names()
