#!/usr/bin/env bash
# Render build script — CPU-only PyTorch (smaller) + app dependencies
set -euo pipefail

pip install --upgrade pip
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
