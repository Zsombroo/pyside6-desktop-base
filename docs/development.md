# Development

Set up the environment as described in the [README quick start](../README.md#quick-start).
Run `scripts/check.sh` before committing. To add or change libraries, see
[Dependencies](dependencies.md).

## Tools

| Tool | Role | Config |
| --- | --- | --- |
| black | formatting | `[tool.black]` |
| ruff | linting (E, F, I, B, UP) | `[tool.ruff]` |
| mypy | static types, strict | `[tool.mypy]` |
| bandit | security scan of `app/` | `[tool.bandit]` |
| pytest + pytest-cov | tests and coverage (fail under 80%) | `[tool.pytest.ini_options]`, `[tool.coverage.*]` |

Run a single tool directly, e.g. `pytest -k name` or `ruff check --fix app`.

## Layout

- `app/` – package (same name in every project); entry point `app/__main__.py`
  - `app/main.py` – `QApplication` setup: names from `pyproject.toml`, translator, main window
  - `app/metadata.py` – reads the project identity from `pyproject.toml`
  - `app/paths.py` – resource root (repo in development, `sys._MEIPASS` when frozen)
  - `app/i18n.py` – `Translator`: installs `translations/<lang>.qm`, remembers the language in QSettings
  - `app/gui/` – `MainWindow` (geometry in QSettings, placeholder central widget) and the `MenuBar` with the Language menu
- `translations/` – Qt Linguist sources (`.ts`); `.qm` files are compiled, not committed
- `tests/` – pytest + pytest-qt tests; QSettings are redirected to a temp folder
- `scripts/` – dev/CI/build helpers
- `docker/windows/` – Windows build image
- `requirements/` – locked dependency files

## Adding UI text

Wrap user-visible strings in `self.tr("...")` and set them in a
`_retranslate()` method that `changeEvent` calls on `QEvent.LanguageChange`
(see `app/gui/main_window.py`). Then update and compile the translations as
described in the [README](../README.md#i18n---internationalization).
