#!/usr/bin/env bash
# Run all quality checks.
set -euo pipefail
cd "$(dirname "$0")/.."

black --check app tests scripts
ruff check app tests scripts
mypy app scripts/windows_version_info.py
bandit -q -r app -c pyproject.toml
pytest
