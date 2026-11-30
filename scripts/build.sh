#!/usr/bin/env bash
# Build a standalone executable with PyInstaller in an isolated venv.
# Usage: scripts/build.sh [--dev|--test]   (default: prod requirements)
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

rm -rf .build-venv
python3 -m venv .build-venv
.build-venv/bin/pip install -r "requirements/$env.txt" pyinstaller
.build-venv/bin/pyside6-lrelease translations/*.ts

# The executable is named after [project] name in pyproject.toml, which is
# bundled too: the app reads its title and version from it at runtime.
name=$(.build-venv/bin/python -m app.metadata name)
.build-venv/bin/pyinstaller --noconfirm --clean --onefile -n "$name" app/__main__.py \
    --add-data "translations/*.qm:translations" \
    --add-data "pyproject.toml:."
echo "Built dist/$name"