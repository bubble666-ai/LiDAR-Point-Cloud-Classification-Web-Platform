"""CPU-friendly training pipeline for PointNet semantic segmentation."""

from __future__ import annotations

import argparse
import random
from pathlib import Path
from typing import List, Tuple

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset

from backend.src.ml.pointnet import PointNetSemSeg
from backend.src.services.preprocess import normalize_points

try:
    import laspy
except ImportError as exc:  # pragma: no cover
    raise SystemExit("laspy is required to train from LAZ/LAS files") from exc

CLASS_ID_MAP = {
    2: 0,  # Ground
    3: 0,
    4: 0,
    5: 1,  # Vegetation
    6: 2,  # Building
    7: 2,
    9: 3,  # Water
}
DEFAULT_CLASSES = [0, 1, 2, 3, 4]


class PointCloudDataset(Dataset):
    """Loads and normalizes LiDAR samples from LAS/LAZ files."""

    def __init__(self, files: List[Path], max_points: int = 4096, max_files: int | None = None) -> None:
        self.samples: List[Tuple[np.ndarray, np.ndarray]] = []
        selected_files = files[:max_files] if max_files else files
        for file_path in selected_files:
            try:
                with laspy.open(file_path) as reader:
                    las = reader.read()
                    coords = np.vstack([las.x, las.y, las.z]).T.astype(np.float32)
                    raw_labels = np.array(las.classification, dtype=np.int64)
            except Exception as exc:  # pragma: no cover
                print(f"Skipping {file_path} due to read error: {exc}")
                continue

            if coords.size == 0 or raw_labels.size == 0:
                continue

            # Downsample deterministically for reproducibility
            total_points = len(coords)
            if total_points > max_points:
                indices = np.random.choice(total_points, size=max_points, replace=False)
                coords = coords[indices]
                raw_labels = raw_labels[indices]

            normalized, _, _ = normalize_points(coords)
            mapped_labels = np.array([self._map_label(label) for label in raw_labels], dtype=np.int64)
            self.samples.append((normalized, mapped_labels))

        if not self.samples:
            raise RuntimeError("No valid point clouds were loaded for training.")

    def _map_label(self, label: int) -> int:
        """Map ASPRS classification codes into the 5 backend classes."""
        return CLASS_ID_MAP.get(int(label), 4)

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> Tuple[np.ndarray, np.ndarray]:
        points, labels = self.samples[idx]
        return points, labels


def collate_fn(batch: List[Tuple[np.ndarray, np.ndarray]]) -> Tuple[torch.Tensor, torch.Tensor]:
    points = [torch.from_numpy(sample[0]) for sample in batch]
    labels = [torch.from_numpy(sample[1]) for sample in batch]
    stacked_points = torch.stack(points, dim=0)  # (B, N, 3)
    stacked_labels = torch.stack(labels, dim=0)  # (B, N)
    return stacked_points, stacked_labels


def train(model: nn.Module, loader: DataLoader, device: torch.device, epochs: int, lr: float, output: Path) -> None:
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)

    model.to(device)
    model.train()

    for epoch in range(epochs):
        running_loss = 0.0
        for batch_points, batch_labels in loader:
            batch_points = batch_points.to(device)
            batch_labels = batch_labels.to(device)

            optimizer.zero_grad()
            logits = model(batch_points)
            loss = criterion(logits, batch_labels)
            loss.backward()
            optimizer.step()
            running_loss += loss.item()

        avg_loss = running_loss / max(1, len(loader))
        print(f"Epoch {epoch + 1}/{epochs} - loss: {avg_loss:.4f}")

    output.parent.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), output)
    print(f"Saved weights to {output}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train PointNet on LAS/LAZ datasets (CPU-friendly).")
    parser.add_argument('--data-dir', type=Path, default=Path('data/raw/usgs'), help='Directory with LAS/LAZ files')
    parser.add_argument('--epochs', type=int, default=1)
    parser.add_argument('--batch-size', type=int, default=2)
    parser.add_argument('--max-points', type=int, default=4096)
    parser.add_argument('--max-files', type=int, default=2, help='Limit number of files for quick CPU training')
    parser.add_argument('--output', type=Path, default=Path('artifacts/pointnet_weights.pt'))
    parser.add_argument('--learning-rate', type=float, default=1e-3)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    files = sorted([path for path in args.data_dir.glob('*.la?')])
    if not files:
        raise SystemExit(f"No LAS/LAZ files found in {args.data_dir}.")

    dataset = PointCloudDataset(files, max_points=args.max_points, max_files=args.max_files)
    model = PointNetSemSeg(num_classes=len(DEFAULT_CLASSES))

    loader = DataLoader(dataset, batch_size=args.batch_size, shuffle=True, collate_fn=collate_fn)
    device = torch.device('cpu')
    train(model, loader, device, args.epochs, args.learning_rate, args.output)


if __name__ == '__main__':
    main()
