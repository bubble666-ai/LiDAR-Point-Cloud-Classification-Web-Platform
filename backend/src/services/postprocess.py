"""Utilities for converting model predictions into API responses."""

from __future__ import annotations

from collections import Counter
from typing import Dict, Iterable, List

import numpy as np

CLASS_LABELS: Dict[int, str] = {
    0: "Ground",
    1: "Vegetation",
    2: "Building",
    3: "Water",
    4: "Other",
}
DEFAULT_CLASS_NAME = "Unknown"


def _class_name(class_id: int) -> str:
    return CLASS_LABELS.get(class_id, DEFAULT_CLASS_NAME)


def format_points(points: np.ndarray, class_ids: Iterable[int]) -> List[Dict[str, float | int | str]]:
    """Attach class metadata to each LiDAR point."""
    records = []
    for coords, class_id in zip(points, class_ids):
        class_id_int = int(class_id)
        records.append(
            {
                "x": float(coords[0]),
                "y": float(coords[1]),
                "z": float(coords[2]),
                "classId": class_id_int,
                "className": _class_name(class_id_int),
            }
        )
    return records


def compute_class_stats(class_ids: Iterable[int]) -> Dict[str, Dict[str, float]]:
    """Aggregate per-class counts and percentages."""
    ids = list(int(i) for i in class_ids)
    total = len(ids)
    counter = Counter(ids)
    stats: Dict[str, Dict[str, float]] = {}
    for class_id, count in counter.items():
        name = _class_name(class_id)
        percent = (count / total * 100) if total else 0.0
        stats[name] = {"count": int(count), "percent": round(percent, 2)}
    return stats


def build_classification_response(points: np.ndarray, class_ids: np.ndarray) -> Dict[str, object]:
    """Return the JSON-serializable API response structure."""
    return {
        "points": format_points(points, class_ids),
        "classStats": compute_class_stats(class_ids),
    }
