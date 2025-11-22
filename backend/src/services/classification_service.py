"""Service coordinating preprocessing, model inference, and response formatting."""

from __future__ import annotations

from functools import lru_cache
from typing import Any, Dict

import numpy as np
import torch
from fastapi import UploadFile

from backend.src.core.config import Settings, get_settings
from backend.src.core.logger import get_logger
from backend.src.ml.model_loader import PointNetModelLoader, get_model_loader
from backend.src.services.postprocess import build_classification_response
from backend.src.services.preprocess import DEFAULT_MAX_POINTS, PointCloudValidationError, prepare_point_cloud

LOGGER = get_logger(__name__)


class ClassificationService:
    """Facade orchestrating the PointNet inference pipeline."""

    def __init__(
        self,
        loader: PointNetModelLoader | None = None,
        max_points: int = DEFAULT_MAX_POINTS,
        max_upload_mb: int = 200,
    ) -> None:
        self.loader = loader or get_model_loader()
        self.max_points = max_points
        self.max_upload_bytes = max_upload_mb * 1024 * 1024

    async def classify(self, upload_file: UploadFile) -> Dict[str, Any]:
        """Run full preprocessing, inference, and response generation."""
        filename = upload_file.filename or "uploaded"
        file_bytes = await upload_file.read()
        file_size = len(file_bytes)
        LOGGER.info("Received file %s (%s bytes)", filename, file_size)

        if file_size == 0:
            raise PointCloudValidationError("Uploaded file is empty.")
        if file_size > self.max_upload_bytes:
            raise PointCloudValidationError(
                f"Uploaded file exceeds the {self.max_upload_bytes // (1024 * 1024)} MB limit."
            )

        prepared = prepare_point_cloud(file_bytes, filename, max_points=self.max_points)
        predictions = self._run_inference(prepared.normalized_points)
        response = build_classification_response(prepared.original_points, predictions)
        LOGGER.info("Classification produced %d labeled points", len(response["points"]))
        return response

    def _run_inference(self, normalized_points: np.ndarray) -> np.ndarray:
        """Perform PointNet inference on normalized points."""
        model = self.loader.get_model()
        device = self.loader.get_device()

        tensor = torch.from_numpy(normalized_points).float().unsqueeze(0)  # (1, N, 3)
        tensor = tensor.to(device)
        with torch.no_grad():
            logits = model(tensor)
            preds = torch.argmax(logits, dim=1).squeeze(0)
        return preds.cpu().numpy()


@lru_cache
def get_classification_service(settings: Settings | None = None) -> ClassificationService:
    """FastAPI dependency injection hook for the ClassificationService."""
    settings = settings or get_settings()
    return ClassificationService(max_upload_mb=settings.max_upload_mb)
