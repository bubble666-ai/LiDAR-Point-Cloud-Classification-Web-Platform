"""Unit tests for preprocessing utilities."""

from pathlib import Path

import numpy as np
import pytest

from backend.src.services import preprocess


def _sample_points():
    return np.array([[0, 0, 0], [1, 1, 1], [-1, -1, -1]], dtype=np.float32)


def test_validate_extension_accepts_supported_files():
    assert preprocess.validate_extension("sample.las") == ".las"
    assert preprocess.validate_extension("sample.PLY") == ".ply"


def test_validate_extension_rejects_invalid_extension():
    with pytest.raises(preprocess.PointCloudValidationError):
        preprocess.validate_extension("data.txt")


def test_normalize_points_centers_and_scales():
    points = _sample_points()
    normalized, centroid, scale = preprocess.normalize_points(points)
    np.testing.assert_array_almost_equal(centroid, np.array([0, 0, 0]))
    assert pytest.approx(scale) == np.sqrt(3)
    assert np.allclose(np.linalg.norm(normalized, axis=1).max(), 1.0)


def test_downsample_points_respects_limit():
    points = np.random.rand(100, 3).astype(np.float32)
    normalized = points.copy()
    down_points, down_norm = preprocess.downsample_points(points, normalized, max_points=10)
    assert len(down_points) == 10
    assert len(down_norm) == 10


def test_downsample_points_pads_small_input():
    points = np.random.rand(5, 3).astype(np.float32)
    normalized = points.copy()
    down_points, down_norm = preprocess.downsample_points(points, normalized, max_points=10)
    assert len(down_points) == 10
    assert len(down_norm) == 10
    # Verify that we have duplicates
    unique_points = np.unique(down_points, axis=0)
    assert len(unique_points) == 5
