#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
    echo 'Prepara el entorno siguiendo README.md.'
    exit 1
fi
exec .venv/bin/python -m streamlit run interfaces/app.py
