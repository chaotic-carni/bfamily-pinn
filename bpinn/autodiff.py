import torch


def derivative(y, x):
    """Returns dy/dx."""
    return torch.autograd.grad(
        y, x, grad_outputs=torch.ones_like(y), create_graph=True
    )[0]
