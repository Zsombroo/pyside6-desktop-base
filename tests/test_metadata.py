import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

from app.metadata import AppMetadata, load_metadata, MetadataError
from app.paths import ROOT

PYPROJECT = ROOT / "pyproject.toml"


def write(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "pyproject.toml"
    path.write_text(text, encoding="utf-8")
    return path


def test_reads_the_repository_pyproject() -> None:
    project = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))["project"]
    meta = load_metadata()
    assert meta.name == project["name"]
    assert meta.version == project["version"]
    assert meta.description == project.get("description", "")


def test_full_metadata(tmp_path: Path) -> None:
    path = write(
        tmp_path,
        """
[project]
name = "stock-tool"
version = "2.3.4"
description = "Counts things"

[tool.app]
title = "Stock Tool"
organization = "ACME Kft."
""",
    )
    assert load_metadata(path) == AppMetadata(
        name="stock-tool",
        version="2.3.4",
        description="Counts things",
        title="Stock Tool",
        organization="ACME Kft.",
    )


def test_only_name_and_version_are_required(tmp_path: Path) -> None:
    path = write(tmp_path, '[project]\nname = "my-app"\nversion = "0.1.0"\n')
    meta = load_metadata(path)
    assert meta.title == "my-app"
    assert meta.organization == "my-app"
    assert meta.description == ""


@pytest.mark.parametrize(
    "text",
    [
        '[project]\nversion = "0.1.0"\n',
        '[project]\nname = "my-app"\n',
        '[project]\nname = ""\nversion = "0.1.0"\n',
        '[tool.app]\ntitle = "x"\n',
        "not toml [",
    ],
)
def test_invalid_pyproject_raises(tmp_path: Path, text: str) -> None:
    with pytest.raises(MetadataError):
        load_metadata(write(tmp_path, text))


def test_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(MetadataError):
        load_metadata(tmp_path / "nope.toml")


@pytest.mark.parametrize("field", ["name", "version", "title", "organization"])
def test_cli_prints_a_field(field: str) -> None:
    result = subprocess.run(
        [sys.executable, "-m", "app.metadata", field],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.strip() == getattr(load_metadata(), field)


def test_cli_rejects_unknown_field() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "app.metadata", "colour"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert "name" in result.stderr


def test_cli_main_in_process(capsys: pytest.CaptureFixture[str]) -> None:
    from app.metadata import main

    assert main(["version"]) == 0
    assert capsys.readouterr().out.strip() == load_metadata().version
    assert main([]) == 2
