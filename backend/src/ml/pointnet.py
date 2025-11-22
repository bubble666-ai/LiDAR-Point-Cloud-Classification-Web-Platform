"""Simplified PointNet implementation for semantic segmentation."""

from __future__ import annotations

import torch
from torch import nn


class SharedMLP(nn.Module):
    """Shared multi-layer perceptron using 1D convolutions."""

    def __init__(self, in_channels: int, out_channels: int) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv1d(in_channels, out_channels, kernel_size=1, bias=False),
            nn.BatchNorm1d(out_channels),
            nn.ReLU(inplace=True),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


class PointNetSemSeg(nn.Module):
    """PointNet variant tailored for LiDAR semantic segmentation."""

    def __init__(self, num_classes: int) -> None:
        super().__init__()
        self.num_classes = num_classes

        self.mlp1 = SharedMLP(3, 64)
        self.mlp2 = SharedMLP(64, 128)
        self.mlp3 = SharedMLP(128, 128)
        self.mlp4 = SharedMLP(128, 256)
        self.mlp5 = SharedMLP(256, 512)

        self.feature_conv = SharedMLP(512 + 256, 256)
        self.classifier = nn.Sequential(
            SharedMLP(256, 256),
            nn.Dropout(p=0.3),
            SharedMLP(256, 128),
            nn.Conv1d(128, num_classes, kernel_size=1),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass.

        Args:
            x: Tensor shaped (batch_size, num_points, 3).
        Returns:
            Tensor of shape (batch_size, num_classes, num_points).
        """
        if x.ndim != 3 or x.size(-1) != 3:
            raise ValueError("Input tensor must be (B, N, 3)")

        x = x.transpose(2, 1)  # (B, 3, N)
        x1 = self.mlp1(x)
        x2 = self.mlp2(x1)
        x3 = self.mlp3(x2)
        x4 = self.mlp4(x3)
        x5 = self.mlp5(x4)

        global_feature = torch.max(x5, dim=2, keepdim=True)[0]
        global_repeated = global_feature.repeat(1, 1, x4.size(2))
        features = torch.cat([x4, global_repeated], dim=1)

        features = self.feature_conv(features)
        logits = self.classifier(features)
        return logits
