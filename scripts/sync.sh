#!/usr/bin/env bash
# Sync the active virtualenv to a locked requirements file.
# Usage: scripts/sync.sh [--dev|--test]   (default: prod)
# Note: pip-sync removes packages not in the file, so only run in a venv.
set -euo pipefail
cd "$(dirname "$0")/.."

env=prod
for arg in "$@"; do
    case "$arg" in
        --dev) env=dev ;;
        --test) env=test ;;
        *) echo "Usage: $0 [--dev|--test]" >&2; exit 2 ;;
    esac
done

if [[ -z "${VIRTUAL_ENV:-}" ]]; then
    echo "Error: activate a virtualenv first (refusing to sync system Python)." >&2
    exit 1
fi

# pip-sync is run via pip-tools installed outside the target venv when the
# target requirements don't include it (prod/test); otherwise use the venv's.
if command -v pip-sync >/dev/null 2>&1; then
    pip-sync --python-executable "$VIRTUAL_ENV/bin/python" "requirements/$env.txt"
else
    echo "Error: pip-sync not found. Install pip-tools outside the venv (pipx install pip-tools)." >&2
    exit 1
fi

if [[ "$env" != prod ]]; then
    "$VIRTUAL_ENV/bin/python" -m pip install -e . --no-deps
fi
