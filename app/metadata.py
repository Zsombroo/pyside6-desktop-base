"""Project identity, read from pyproject.toml – the only file to edit per project.

``[project]`` gives ``name`` and ``version`` (required) and ``description``;
the optional ``[tool.app]`` table gives the window ``title`` and the
``organization`` (QSettings / Windows company name). Both default to ``name``.

Stdlib only, so build scripts can use it without Qt installed:

    python3 -m app.metadata name|version|description|title|organization
"""

import sys
import tomllib
from collections.abc import Sequence
from dataclasses import dataclass, fields
from pathlib import Path

from app.paths import PYPROJECT


class MetadataError(Exception):
    """pyproject.toml is missing or lacks required project fields."""


@dataclass(frozen=True)
class AppMetadata:
    name: str
    version: str
    description: str
    title: str
    organization: str


def _text(table: dict[str, object], key: str) -> str:
    value = table.get(key, "")
    return value.strip() if isinstance(value, str) else ""


def load_metadata(path: Path = PYPROJECT) -> AppMetadata:
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise MetadataError(f"Cannot read {path}: {exc}") from exc

    project = data.get("project", {})
    tool = data.get("tool", {})
    app = tool.get("app", {}) if isinstance(tool, dict) else {}
    if not isinstance(project, dict) or not isinstance(app, dict):
        raise MetadataError(f"Invalid [project] or [tool.app] table in {path}")

    name = _text(project, "name")
    version = _text(project, "version")
    if not name or not version:
        raise MetadataError(f"[project] name and version must be set in {path}")
    return AppMetadata(
        name=name,
        version=version,
        description=_text(project, "description"),
        title=_text(app, "title") or name,
        organization=_text(app, "organization") or name,
    )


FIELDS = tuple(f.name for f in fields(AppMetadata))


def main(argv: Sequence[str]) -> int:
    if len(argv) != 1 or argv[0] not in FIELDS:
        print(f"usage: python -m app.metadata {{{'|'.join(FIELDS)}}}", file=sys.stderr)
        return 2
    print(getattr(load_metadata(), argv[0]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
