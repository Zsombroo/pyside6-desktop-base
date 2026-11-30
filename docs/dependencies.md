# Dependencies and locking

Dependencies are declared in `pyproject.toml`: runtime deps in `[project]`,
plus the `test` and `dev` extras. Lock files in `requirements/` are generated
by `scripts/lock.sh`, committed, and never edited by hand.

| Environment | Lock file | Contents | Used for |
| --- | --- | --- | --- |
| prod | `requirements/prod.txt` | runtime deps | [building the binary](building.md) |
| test | `requirements/test.txt` | prod + `test` extra | CI |
| dev | `requirements/dev.txt` | prod + `test` + `dev` extras | [development](development.md) |

## Adding or changing a library

1. Edit `pyproject.toml`: `dependencies` for runtime libs, the `test` extra for
   test-only tools, the `dev` extra for dev-only tools. To change a version,
   edit the pin (e.g. `PySide6==6.12`).
2. `scripts/lock.sh` – regenerates `requirements/*.txt`.
3. `scripts/sync.sh --dev` (or `--test`) – installs the result in your venv.
4. Commit `pyproject.toml` and `requirements/` together.

A library imported at runtime but listed only under `dev`/`test` will be
missing from the built binary, because the build uses `prod.txt`.

## Upgrading unpinned libraries

Unpinned or `>=` libraries (ruff, mypy, ...) stay at the locked version until
you upgrade: add `--upgrade` (all) or `--upgrade-package <name>` (one) to the
`pip-compile` calls in `scripts/lock.sh`.

## Syncing

`scripts/sync.sh [--dev|--test]` runs `pip-sync` against the active venv. It
**uninstalls anything not in the lock file**, so it refuses to run outside a
venv. Because prod/test locks don't contain pip-tools, install pip-tools
outside the venv (`pipx install pip-tools`); the script points `pip-sync` at
the venv's interpreter.
