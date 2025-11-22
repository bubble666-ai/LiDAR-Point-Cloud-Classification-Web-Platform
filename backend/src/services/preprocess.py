"""Point cloud ingestion, validation, normalization, and downsampling."""

from __future__ import annotations

import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Tuple

import laspy
import numpy as np
import open3d as o3d

SUPPORTED_EXTENSIONS = (".las", ".laz", ".ply")
DEFAULT_MAX_POINTS = 4096


class PointCloudValidationError(ValueError):
    """Exception raised when point cloud validation fails."""


@dataclass(frozen=True)
class PreparedPointCloud:
    """Container for normalized and original LiDAR samples."""

    original_points: np.ndarray
    normalized_points: np.ndarray
    centroid: np.ndarray
    scale: float


def _write_temp_file(data: bytes, suffix: str) -> tempfile.NamedTemporaryFile:
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    tmp.write(data)
    tmp.flush()
    tmp.close()
    return tmp


def _load_las_points(file_path: Path) -> np.ndarray:
    with laspy.open(file_path) as fh:
        las = fh.read()
        points = np.vstack([las.x, las.y, las.z]).T
    return points


def _load_ply_points(file_path: Path) -> np.ndarray:
    pcd = o3d.io.read_point_cloud(str(file_path))
    if not pcd.has_points():
        raise PointCloudValidationError("Uploaded PLY file contains no points.")
    return np.asarray(pcd.points)


def validate_extension(filename: str) -> str:
    """Ensure we only accept supported files."""
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise PointCloudValidationError(f"Unsupported file extension '{suffix}'.")
    return suffix


def load_point_cloud(data: bytes, filename: str) -> np.ndarray:
    """Decode LAS/LAZ/PLY bytes into an ndarray of XYZ points."""
    suffix = validate_extension(filename)
    tmp_file = _write_temp_file(data, suffix)
    path = Path(tmp_file.name)
    try:
        if suffix in {".las", ".laz"}:
            points = _load_las_points(path)
        else:
            points = _load_ply_points(path)
    finally:
        path.unlink(missing_ok=True)
    if points.size == 0:
        raise PointCloudValidationError("Point cloud must contain at least one point.")
    return points.astype(np.float32)


def normalize_points(points: np.ndarray) -> Tuple[np.ndarray, np.ndarray, float]:
    """Center and scale points to the unit sphere."""
    centroid = points.mean(axis=0)
    centered = points - centroid
    scale = np.max(np.linalg.norm(centered, axis=1))
    scale = float(scale if scale > 0 else 1.0)
    normalized = centered / scale
    return normalized, centroid, scale


def downsample_points(points: np.ndarray, normalized: np.ndarray, max_points: int) -> Tuple[np.ndarray, np.ndarray]:
    """Randomly downsample to the expected PointNet input size."""
    if len(points) == max_points:
        return points, normalized

    if len(points) < max_points:
        # Pad with duplicates if we have fewer points than required
        choice = np.random.choice(len(points), size=max_points - len(points), replace=True)
        extra_points = points[choice]
        extra_norm = normalized[choice]
        return np.concatenate([points, extra_points]), np.concatenate([normalized, extra_norm])

    # Downsample if we have more points
    indices = np.random.choice(len(points), size=max_points, replace=False)
    return points[indices], normalized[indices]


def prepare_point_cloud(data: bytes, filename: str, max_points: int = DEFAULT_MAX_POINTS) -> PreparedPointCloud:
    """Full preprocessing pipeline used by the classification service."""
    raw_points = load_point_cloud(data, filename)
    normalized, centroid, scale = normalize_points(raw_points)
    down_raw, down_norm = downsample_points(raw_points, normalized, max_points=max_points)
    return PreparedPointCloud(
        original_points=down_raw,
        normalized_points=down_norm,
        centroid=centroid,
        scale=scale,
    )
