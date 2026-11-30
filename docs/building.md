# Building

```bash
scripts/build.sh            # prod requirements (default)
scripts/build.sh --test     # build from test.txt
scripts/build.sh --dev      # build from dev.txt
```

The script creates an isolated `.build-venv`, installs the chosen lock file plus
PyInstaller, compiles the translations and runs
`pyinstaller --onefile -n <name> app/__main__.py`, bundling the `.qm` files and
`pyproject.toml` (the app reads its title and version from it at runtime).
`<name>` is `[project] name` from `pyproject.toml`.
Output: `dist/<name>`. The requirements come from the
[lock files](dependencies.md); `.build-venv/`, `build/`, `dist/` and `*.spec`
are git-ignored.

PyInstaller is not pinned and is not part of any lock file; each build uses the
latest release.

## After building

1. Run `./dist/<name>` and check that it starts and the GUI works, ideally on a
   machine without the dev environment.
2. If modules or Qt plugins are missing, add `--hidden-import` or
   `--collect-all` options to `scripts/build.sh` and rebuild.
3. Distribute `dist/<name>`. It only runs on the OS/architecture it was built
   on, so build once per target platform.
4. For a clean rebuild, delete `.build-venv/`, `build/`, `dist/` and `*.spec`.

## Windows executable (Docker)

```bash
scripts/build-windows.sh                # -> dist/windows/<name>-<version>-windows-x64.exe
scripts/build-windows.sh --no-cache     # extra args go to `docker build`
```

Windows containers cannot run on a Linux host, so
[`docker/windows/Dockerfile`](../docker/windows/Dockerfile) is a Linux image
that runs the **Windows** Python and PyInstaller under Wine. Wine lives only
inside the image; the host needs nothing but Docker with BuildKit (the default
since Docker 23; with an older engine install the `buildx` plugin).

What the image does:

1. Installs Wine (Debian trixie) and the official Windows Python from its
   NuGet package. `PYTHON_VERSION` and `PYTHON_NUPKG_SHA256` are build args;
   update them together, matching `requires-python`.
2. Installs `requirements/prod.txt` plus PyInstaller (unpinned like the Linux
   build; pin with `--build-arg PYINSTALLER_SPEC=pyinstaller==X.Y.Z`). This
   layer is cached, so later builds only redo the steps below.
3. Compiles the translations, writes a Windows version resource from
   `pyproject.toml` (`scripts/windows_version_info.py`), and runs
   `pyinstaller --onefile --windowed` (no console window). Name and version
   are read inside the container with `python -m app.metadata`, so the host
   needs no Python.
4. Checks the bundle: Qt, its Windows platform plugin (`qwindows.dll`) and
   `pyproject.toml` must be inside, the ICU stub (below) must not be.
5. Exports only `<name>-<version>-windows-x64.exe`
   (`--target artifact --output type=local`); no container is left behind.

**Why there is a C file in `docker/windows/`:** PySide6's `Qt6Core.dll`
imports `icuuc.dll`, a system library of Windows 10 1903+ that Wine does not
provide, so Qt cannot even load under Wine (`STATUS_DLL_NOT_FOUND`,
exit code 3221225781). [`icuuc_stub.c`](../docker/windows/icuuc_stub.c) is
cross-compiled with MinGW into a stand-in DLL that is placed only in the Wine
prefix's System32 during the build; it reports every ICU charset converter as
unsupported, which Qt tolerates. PyInstaller never bundles DLLs from the
Windows directory, and step 4 fails the build if the stub would ship, so the
released `.exe` uses the real system ICU on Windows.

`.dockerignore` is an allowlist: only `app/`, `pyproject.toml`,
`translations/*.ts`, `requirements/prod.txt`, the version script and the ICU
stub source enter the build context.

If Docker runs as root (e.g. via `sudo`), `dist/windows/` ends up owned by
root; remove it with `sudo rm -rf dist/windows` when cleaning.

The first build downloads Debian, Wine, Python and PySide6 (about 1 GB) and
takes several minutes; later builds reuse the cached layers.

### Releasing

1. Set `version` in `pyproject.toml` (numeric, e.g. `1.0.0`; Windows needs 2-4
   numeric parts) and reinstall (`pip install -e . --no-deps`).
2. `scripts/check.sh`, then `scripts/build.sh` and `scripts/build-windows.sh`.
3. Test the `.exe` on a real Windows 10/11 machine: start it, use the main
   features, switch language. The file's Properties → Details tab shows the
   version. The executable is not code-signed, so Windows
   SmartScreen warns on first start ("More info" → "Run anyway").
