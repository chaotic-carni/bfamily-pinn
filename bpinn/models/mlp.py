import torch
from torch import nn

from bpinn.models.registry import MODELS

ACTIVATIONS = {"tanh": nn.Tanh, "relu": nn.ReLU}


@MODELS.register("mlp")
class MLP(nn.Module):
    """A Multilayer Perceptron (MLP) is the most basic neural
    network which consists of hidden layers, followed by activation
    which have width
    number of neurons in each layer"""

    def __init__(self, in_dim, out_dim, width, depth, activation):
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

        # Xavier-normal weights, zero biases (standard for tanh nets)
        for m in self.modules():
            if isinstance(m, nn.Linear):
                nn.init.xavier_normal_(m.weight)
                nn.init.zeros_(m.bias)

    def forward(self, x):
        return self.net(x)
