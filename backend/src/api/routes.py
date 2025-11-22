"""API route definitions."""

from __future__ import annotations

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from backend.src.core.logger import get_logger
from backend.src.schemas.response_schemas import ClassificationResponse, ErrorResponse
from backend.src.services.classification_service import ClassificationService, get_classification_service
from backend.src.services.preprocess import PointCloudValidationError

LOGGER = get_logger(__name__)

router = APIRouter()


@router.get("/health", tags=["system"], summary="Service health probe")
async def health_check() -> dict[str, str]:
    """Simple health endpoint for readiness/liveness probes."""
    return {"status": "ok"}


@router.post(
    "/classify",
    tags=["classification"],
    response_model=ClassificationResponse,
    responses={
        status.HTTP_422_UNPROCESSABLE_ENTITY: {"model": ErrorResponse},
        status.HTTP_500_INTERNAL_SERVER_ERROR: {"model": ErrorResponse},
    },
    summary="Run PointNet inference on an uploaded LiDAR file",
)
async def classify_point_cloud(
    file: UploadFile = File(...),
    service: ClassificationService = Depends(get_classification_service),
) -> ClassificationResponse:
    """Accept a point cloud upload, run inference, and return structured predictions."""
    try:
        result = await service.classify(file)
        return ClassificationResponse(**result)
    except PointCloudValidationError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001 - ensure we log unexpected failures
        LOGGER.exception("Unexpected failure during classification: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Classification failed. Please try again later.",
        ) from exc
