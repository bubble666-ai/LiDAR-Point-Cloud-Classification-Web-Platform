# PowerShell script to set up the development environment on Windows

Write-Host "Setting up development environment..." -ForegroundColor Cyan

# Check for Python
if (-not (Get-Command "python" -ErrorAction SilentlyContinue)) {
    Write-Error "Python is not installed or not in PATH."
    exit 1
}

# Create virtual environment
if (-not (Test-Path ".venv_win")) {
    Write-Host "Creating virtual environment (.venv_win)..."
    python -m venv .venv_win
} else {
    Write-Host "Virtual environment (.venv_win) already exists."
}

# Activate virtual environment
Write-Host "Activating virtual environment..."
& .\.venv_win\Scripts\Activate.ps1

# Install backend dependencies
Write-Host "Installing backend dependencies..."
pip install -r backend/requirements.txt

# Install frontend dependencies
if (Test-Path "frontend/package.json") {
    Write-Host "Installing frontend dependencies..."
    Push-Location frontend
    npm install
    Pop-Location
} else {
    Write-Warning "frontend/package.json not found. Skipping frontend install."
}

Write-Host "Setup complete!" -ForegroundColor Green
Write-Host "To activate the environment, run: .\.venv_win\Scripts\Activate.ps1"
