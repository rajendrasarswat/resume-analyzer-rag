#!/usr/bin/env bash
# Render build — lightweight deps (no PyTorch). Uses Gemini embeddings API.
set -euo pipefail

pip install --upgrade pip
pip install -r requirements-render.txt
