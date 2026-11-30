# Qt App

Base repository for PySide6 desktop applications (Python 3.14): a main window
with remembered geometry (QSettings), Hungarian/English UI translations with a
Language menu, locked dependencies, quality checks, and executable builds for
Linux and Windows (Windows via Docker, from a Linux host).

![Main window of the running app, with the Language menu and the placeholder text](docs/images/screenshot.png)

## Starting a new project from this base

1. In `pyproject.toml` set `[project] name` (executable name, QSettings folder)
   and, optionally, `description`, `[tool.app] title` (window title) and
   `[tool.app] organization`. Everything else reads these values; no files or
   folders need renaming.
2. Change the title line of this README.
3. `scripts/lock.sh`, then `scripts/sync.sh --dev` (see Quick start).

The code always lives in the `app/` package; replace the placeholder central
widget in `app/gui/main_window.py` with your own UI.

## Quick start

```bash
python -m venv venv
source venv/bin/activate
pipx install pip-tools        # pip-sync/pip-compile, kept outside the venv
scripts/sync.sh --dev         # install locked dev dependencies + the app (editable)
pyside6-lrelease translations/*.ts   # compile translations once
scripts/check.sh              # format, lint, types, security, tests
python -m app
```

## Scripts

| Script | Purpose | Details |
| --- | --- | --- |
| `scripts/lock.sh` | Regenerate `requirements/{prod,test,dev}.txt` from `pyproject.toml` | [Dependencies](docs/dependencies.md) |
| `scripts/sync.sh [--dev\|--test]` | Sync the active venv to a lock file (default: prod) | [Dependencies](docs/dependencies.md#syncing) |
| `scripts/build.sh [--dev\|--test]` | Build a standalone Linux executable into `dist/<name>` | [Building](docs/building.md) |
| `scripts/build-windows.sh` | Build the Windows `.exe` in Docker into `dist/windows/` (Linux host, only Docker needed) | [Building](docs/building.md#windows-executable-docker) |
| `scripts/check.sh` | black, ruff, mypy, bandit, pytest + coverage | [Development](docs/development.md) |

## i18n - Internationalization

The UI language (Hungarian by default, English) is chosen in the Language menu
and remembered in QSettings. Update the translation sources after changing UI
text, write the translation of each source into its `<translation>` tag, then
compile. The build scripts compile translations automatically.

```bash
# Update translation files
pyside6-lupdate -no-obsolete $(find app -name '*.py') -ts translations/hu_HU.ts translations/en_US.ts

# Compile translations
pyside6-lrelease translations/hu_HU.ts translations/en_US.ts
```

## Docs

- [Development](docs/development.md) – tools, checks, project layout, adding UI text
- [Dependencies](docs/dependencies.md) – lock files, adding/changing/upgrading libraries, syncing
- [Building](docs/building.md) – Linux and Windows executables, releasing
