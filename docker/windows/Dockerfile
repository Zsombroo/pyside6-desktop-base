# syntax=docker/dockerfile:1
#
# Build the Windows x64 executable on a Linux Docker host.
#
# Windows containers cannot run on Linux, so this Linux image runs the
# *Windows* Python + PyInstaller under Wine and produces a native Windows
# executable. The host only needs Docker (with BuildKit, the default).
#
#   scripts/build-windows.sh      ->  dist/windows/<name>-<version>-windows-x64.exe
#
# <name> and <version> come from [project] in pyproject.toml (app/metadata.py);
# nothing in this file is project-specific.
#
# Stages: icu-stub (build-time stand-in for Windows' icuuc.dll),
#         toolchain (Wine, Windows Python, dependencies – cached),
#         build (translations, version resource, PyInstaller, checks),
#         artifact (just the .exe, exported with `docker build --output`).

ARG DEBIAN_IMAGE=debian:trixie-slim

# ---------------------------------------------------------------- icu-stub
# Qt6Core.dll needs the Windows system library icuuc.dll, which Wine lacks.
# See icuuc_stub.c: it lets Qt load inside this image and is never shipped.
FROM ${DEBIAN_IMAGE} AS icu-stub
RUN apt-get update \
 && apt-get install -y --no-install-recommends gcc-mingw-w64-x86-64-win32 \
 && rm -rf /var/lib/apt/lists/*
COPY docker/windows/icuuc_stub.c /src/icuuc_stub.c
RUN mkdir -p /out \
 && x86_64-w64-mingw32-gcc -Wall -Wextra -Werror -std=c11 -O2 -shared \
        -static-libgcc -s -o /out/icuuc.dll /src/icuuc_stub.c

# --------------------------------------------------------------- toolchain
FROM ${DEBIAN_IMAGE} AS toolchain

# Must match requires-python in pyproject.toml. Update both values together:
# https://api.nuget.org/v3-flatcontainer/python/index.json
ARG PYTHON_VERSION=3.14.10
ARG PYTHON_NUPKG_SHA256=f54ba67c9951c3d773ea47d2bb095150c037c399f0423a968bcda22809241784

ENV DEBIAN_FRONTEND=noninteractive \
    WINEARCH=win64 \
    WINEPREFIX=/opt/wine \
    WINEDEBUG=-all \
    WINEDLLOVERRIDES="mscoree,mshtml=" \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    XDG_RUNTIME_DIR=/tmp/xdg-runtime

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
        wine wine64 ca-certificates curl unzip \
 && rm -rf /var/lib/apt/lists/* \
 && mkdir -m 700 -p "${XDG_RUNTIME_DIR}"

# `winpython ...` runs the Windows Python and waits for Wine to settle, so
# each RUN step leaves no Wine processes behind.
RUN printf '%s\n' \
        '#!/bin/sh' \
        "wine 'C:\\Python\\python.exe' \"\$@\"" \
        'status=$?' \
        'wineserver -w' \
        'exit $status' \
        > /usr/local/bin/winpython \
 && chmod +x /usr/local/bin/winpython

# Windows Python from the official NuGet package: a plain zip with pip
# included, so no installer has to run under Wine.
RUN curl -fsSL -o /tmp/python.nupkg \
        "https://api.nuget.org/v3-flatcontainer/python/${PYTHON_VERSION}/python.${PYTHON_VERSION}.nupkg" \
 && echo "${PYTHON_NUPKG_SHA256}  /tmp/python.nupkg" | sha256sum -c - \
 && wine wineboot --init && wineserver -w \
 && unzip -q /tmp/python.nupkg 'tools/*' -d /tmp/python \
 && mv /tmp/python/tools "${WINEPREFIX}/drive_c/Python" \
 && rm -rf /tmp/python /tmp/python.nupkg \
 && winpython --version

# Build-time only: makes Qt6Core.dll loadable under Wine (lrelease, PyInstaller
# hooks). Lives in the Wine prefix's System32, like the real one on Windows.
COPY --from=icu-stub /out/icuuc.dll ${WINEPREFIX}/drive_c/windows/system32/icuuc.dll

WORKDIR /src

# Dependencies first, so code changes don't reinstall them. PyInstaller is
# not locked (same as scripts/build.sh); pin it with
# --build-arg PYINSTALLER_SPEC=pyinstaller==X.Y.Z for a reproducible build.
ARG PYINSTALLER_SPEC=pyinstaller
COPY requirements/prod.txt requirements/prod.txt
RUN winpython -m pip install --no-warn-script-location \
        -r requirements/prod.txt "${PYINSTALLER_SPEC}"

# ------------------------------------------------------------------- build
FROM toolchain AS build

COPY pyproject.toml pyproject.toml
COPY translations translations
COPY scripts/windows_version_info.py scripts/windows_version_info.py
COPY app app

RUN wine 'C:\Python\Scripts\pyside6-lrelease.exe' translations/*.ts \
 && wineserver -w \
 && ls translations/*.qm

# The executable is named after [project] name; pyproject.toml is bundled
# because the app reads its title/version from it at runtime. Wine's console
# output ends lines with CR, hence `tr -d '\r'`.
RUN mkdir -p build /out \
 && winpython -m app.metadata name | tr -d '\r' > build/name \
 && winpython -m app.metadata version | tr -d '\r' > build/version \
 && name=$(cat build/name) && version=$(cat build/version) \
 && test -n "$name" && test -n "$version" \
 && winpython scripts/windows_version_info.py build/version_info.txt \
 && winpython -m PyInstaller --noconfirm --clean \
        --onefile --windowed \
        --name "$name" \
        --version-file build/version_info.txt \
        --add-data "translations/*.qm;translations" \
        --add-data "pyproject.toml;." \
        app/__main__.py \
 && cp "dist/$name.exe" "/out/$name-$version-windows-x64.exe" \
 && ls -l /out

# Sanity checks on the bundle: Qt and its Windows platform plugin must be in
# it (PyInstaller's Qt hooks worked), as must pyproject.toml; the build-time
# ICU stub must not be.
RUN name=$(cat build/name) \
 && wine 'C:\Python\Scripts\pyi-archive_viewer.exe' --list --recursive \
        "dist/$name.exe" > build/bundle-contents.txt \
 ; wineserver -w \
 ; grep -qi 'Qt6Core.dll' build/bundle-contents.txt \
 && grep -qi 'qwindows.dll' build/bundle-contents.txt \
 && grep -qi 'pyproject.toml' build/bundle-contents.txt \
 && ! grep -qi 'icuuc' build/bundle-contents.txt \
 || { echo 'Bundle check failed:'; cat build/bundle-contents.txt; exit 1; }

# ---------------------------------------------------------------- artifact
FROM scratch AS artifact
COPY --from=build /out/ /
