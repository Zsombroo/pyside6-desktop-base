#!/usr/bin/env bash
# Build the Windows executable in Docker (Wine + Windows Python inside the
# image); the host only needs Docker with BuildKit.
# Usage: scripts/build-windows.sh [extra docker build args, e.g. --no-cache]
# Output: dist/windows/<name>-<version>-windows-x64.exe  (from pyproject.toml)
set -euo pipefail
cd "$(dirname "$0")/.."

out=dist/windows
mkdir -p "$out"

DOCKER_BUILDKIT=1 docker build \
    --file docker/windows/Dockerfile \
    --target artifact \
    --output "type=local,dest=$out" \
    "$@" \
    .

echo "Built:"
ls -1t "$out"/*-windows-x64.exe | head -n 1
