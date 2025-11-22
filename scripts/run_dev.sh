#!/usr/bin/env bash
set -euo pipefail

python -m venv .venv || true
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.src.main:app --reload &
BACKEND_PID=$!

pushd frontend
npm install
npm run dev -- --host 0.0.0.0 --port 5173
popd

kill $BACKEND_PID
