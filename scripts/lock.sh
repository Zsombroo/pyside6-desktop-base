#!/usr/bin/env bash
# Regenerate locked requirements files from pyproject.toml.
set -euo pipefail
cd "$(dirname "$0")/.."

pip-compile pyproject.toml -o requirements/prod.txt
pip-compile pyproject.toml --extra test -o requirements/test.txt
pip-compile pyproject.toml --extra test --extra dev -o requirements/dev.txt
