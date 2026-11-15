"""Utilities for loading the PointNet model with lazy initialization."""

from __future__ import annotations

from pathlib import Path
from threading import Lock
from typing import Optional

import torch

from backend.src.core.logger import get_logger
from backend.src.ml.pointnet import PointNetSemSeg

LOGGER = get_logger(__name__)

DEFAULT_NUM_CLASSES = 5  # TODO: make configurable via metadata/model card.
# Single canonical copy of the weights lives in artifacts/ (train script writes there too).
_DEFAULT_WEIGHTS = Path(__file__).resolve().parents[3] / "artifacts" / "pointnet_weights.pt"
_MODEL_LOADER: Optional["PointNetModelLoader"] = None


class PointNetModelLoader:
    """Lazy-loader wrapper ensuring a single PointNet instance per process."""

    def __init__(self, weights_path: Optional[str] = None, num_classes: int = DEFAULT_NUM_CLASSES) -> None:
        self.num_classes = num_classes
        self.weights_path = Path(weights_path) if weights_path else _DEFAULT_WEIGHTS
        self._model: Optional[PointNetSemSeg] = None
        self._device: Optional[torch.device] = None
        self._lock = Lock()

    def _initialize_model(self) -> None:
        """Instantiate and move the model to the appropriate device."""
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        LOGGER.info("Initializing PointNet on device %s", device)
        model = PointNetSemSeg(num_classes=self.num_classes)

        if self.weights_path.exists():
            try:
                state = torch.load(self.weights_path, map_location=device)
                if isinstance(state, dict) and "state_dict" in state:
                    state = state["state_dict"]
                model.load_state_dict(state)
                LOGGER.info("Loaded pretrained weights from %s", self.weights_path)
            except Exception as exc:  # noqa: BLE001 - log unexpected load issues
                LOGGER.error("Failed to load weights (%s). Using random init.", exc)
        else:
            LOGGER.warning(
                "Weights file %s not found. Using randomly initialized weights.", self.weights_path
            )

        model.to(device)
        model.eval()
        self._model = model
        self._device = device

    def get_model(self) -> PointNetSemSeg:
        """Return the shared PointNet model instance."""
        if self._model is None:
            with self._lock:
                if self._model is None:
                    self._initialize_model()
        return self._model  # type: ignore[return-value]

    def get_device(self) -> torch.device:
        """Return the torch device the model is hosted on."""
        if self._device is None:
            _ = self.get_model()
        return self._device  # type: ignore[return-value]


def get_model_loader() -> PointNetModelLoader:
    """Return a module-level singleton loader."""
    global _MODEL_LOADER  # type: ignore[redeclaration]
    if _MODEL_LOADER is None:
        _MODEL_LOADER = PointNetModelLoader()
    return _MODEL_LOADER
