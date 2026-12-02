#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${PROJECT_DIR}/.venv"

if ! command -v python3 >/dev/null 2>&1; then
    printf 'Error: python3 is required but was not found in PATH.\n' >&2
    exit 1
fi

python3 -m venv "$VENV_DIR"
"$VENV_DIR/bin/python" -m pip install -r "$PROJECT_DIR/requirements.txt"

printf '\nDependencies installed. Activate the environment with:\n'
printf '  source "%s/bin/activate"\n' "$VENV_DIR"
