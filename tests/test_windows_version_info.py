import ast
import importlib.util
from pathlib import Path
from types import ModuleType

import pytest

from app.metadata import load_metadata
from app.paths import ROOT

SCRIPT = ROOT / "scripts" / "windows_version_info.py"


def load_script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("windows_version_info", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("1.0.0", (1, 0, 0, 0)),
        ("1.2", (1, 2, 0, 0)),
        ("2.10.3.4", (2, 10, 3, 4)),
    ],
)
def test_version_tuple(text: str, expected: tuple[int, ...]) -> None:
    assert load_script().version_tuple(text) == expected


@pytest.mark.parametrize("text", ["", "1", "1.0.0rc1", "1.0.0.0.0", "a.b.c", "1.70000"])
def test_version_tuple_rejects_invalid(text: str) -> None:
    with pytest.raises(ValueError):
        load_script().version_tuple(text)


def string_structs(text: str) -> dict[str, str]:
    tree = ast.parse(text, mode="eval")  # PyInstaller evaluates one expression
    assert isinstance(tree.body, ast.Call)
    return {
        call.args[0].value: call.args[1].value
        for call in ast.walk(tree)
        if isinstance(call, ast.Call)
        and isinstance(call.func, ast.Name)
        and call.func.id == "StringStruct"
        and isinstance(call.args[0], ast.Constant)
        and isinstance(call.args[1], ast.Constant)
    }


def test_render_version_info() -> None:
    text = load_script().render_version_info(
        version="1.0.0",
        company="Zsombroo",
        product="Qt App",
        description="It's a test",
        exe_name="qtapp.exe",
    )
    assert "filevers=(1, 0, 0, 0)" in text
    assert "prodvers=(1, 0, 0, 0)" in text
    strings = string_structs(text)
    assert strings["FileVersion"] == "1.0.0"
    assert strings["ProductVersion"] == "1.0.0"
    assert strings["CompanyName"] == "Zsombroo"
    assert strings["FileDescription"] == "It's a test"
    assert strings["InternalName"] == "qtapp"
    assert strings["OriginalFilename"] == "qtapp.exe"
    assert strings["ProductName"] == "Qt App"


def test_script_writes_file_from_pyproject(tmp_path: Path) -> None:
    meta = load_metadata()
    out = tmp_path / "version_info.txt"
    assert load_script().main([str(out)]) == 0
    strings = string_structs(out.read_text(encoding="utf-8"))
    assert strings["ProductVersion"] == meta.version
    assert strings["ProductName"] == meta.title
    assert strings["CompanyName"] == meta.organization
    assert strings["OriginalFilename"] == f"{meta.name}.exe"
    assert strings["FileDescription"] == (meta.description or meta.title)


def test_script_usage_error() -> None:
    assert load_script().main([]) == 2
