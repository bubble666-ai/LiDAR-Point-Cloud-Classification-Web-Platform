"""Tests for the PointNet model implementation."""

import torch
import pytest

from backend.src.ml.pointnet import PointNetSemSeg


def test_pointnet_forward_pass_shapes():
    batch_size, num_points, num_classes = 2, 128, 5
    model = PointNetSemSeg(num_classes=num_classes)
    input_tensor = torch.rand(batch_size, num_points, 3)
    output = model(input_tensor)
    assert output.shape == (batch_size, num_classes, num_points)


def test_pointnet_rejects_invalid_shape():
    model = PointNetSemSeg(num_classes=4)
    invalid = torch.rand(2, 64, 4)
    with pytest.raises(ValueError):
        model(invalid)
