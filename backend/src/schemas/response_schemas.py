"""Pydantic schemas shared across API and service layers."""

from __future__ import annotations

from typing import Dict, List

from pydantic import BaseModel, Field


class PointRecord(BaseModel):
    """Individual LiDAR point decorated with classification metadata."""

    x: float
    y: float
    z: float
    classId: int = Field(..., ge=0)
    className: str


class ClassStats(BaseModel):
    """Per-class aggregate counts and percentages."""

    count: int = Field(..., ge=0)
    percent: float = Field(..., ge=0.0)


class ClassificationResponse(BaseModel):
    """Response contract returned by /classify."""

    points: List[PointRecord]
    classStats: Dict[str, ClassStats]


class ErrorResponse(BaseModel):
    """Standard error representation."""

    detail: str
