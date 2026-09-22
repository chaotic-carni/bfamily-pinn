"""Training utilities: loss combination (and, next, the training loop)."""
from bpinn.losses import LOSSES

def compute_loss(model, batch, terms, cfg):
    """Weighted sum of the listed loss terms. Returns (total, parts), where parts holds each term's unweighted value"""
    total = 0
    parts = {}
    if terms.length == 0:
        raise ValueError("At least 1 loss term required")
    for term in terms:
        name = term["name"]
        weight = term["weight"]
        if weight < 0 :
            raise ValueError(f"{name} loss cannot have negative weight, current weight is {weight}")
        loss_fn = LOSSES.get(name)
        loss = loss_fn(model, batch, cfg)
        total += weight * loss
        parts[name]=loss.item()
    return total, parts
