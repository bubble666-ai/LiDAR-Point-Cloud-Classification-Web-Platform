#!/usr/bin/env bash
set -euo pipefail

python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
pushd frontend
npm install
npm run build
popd
