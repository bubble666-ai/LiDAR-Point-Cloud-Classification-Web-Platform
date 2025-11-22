# LiDAR Point Cloud Classification Web Platform

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.12+-blue.svg)
![React](https://img.shields.io/badge/react-18.0+-61dafb.svg)

A production-grade web application for uploading, processing, and visualizing 3D LiDAR point clouds. This platform uses **PointNet** for semantic segmentation to classify points into categories like Ground, Vegetation, and Buildings.

## 🚀 Features
- **3D Visualization**: Interactive viewer powered by Three.js.
- **AI-Powered Classification**: Semantic segmentation using PyTorch & PointNet.
- **Modern UI**: Premium "Glassmorphism" design aesthetic.
- **Format Support**: Handles `.las`, `.laz`, and `.ply` files.

## 🛠️ Tech Stack
- **Backend**: FastAPI, PyTorch, Uvicorn
- **Frontend**: React, Vite, Three.js
- **Data Processing**: Laspy, Open3D, NumPy

## 📦 Installation

### Prerequisites
- Python 3.12+
- Node.js 18+

### Quick Start (Windows)
1.  **Setup Environment**:
    ```powershell
    ./scripts/setup_dev.ps1
    ```
2.  **Run Backend**:
    ```powershell
    .\.venv_win\Scripts\Activate.ps1
    uvicorn backend.src.main:app --reload
    ```
3.  **Run Frontend**:
    ```powershell
    cd frontend
    npm run dev
    ```

## 📚 Documentation
See [docs/project_overview.md](docs/project_overview.md) for a detailed overview of the project, its architecture, and applications.

## 🤝 Contributing
Contributions are welcome! Please open an issue or submit a pull request.

## 📄 License
MIT License
