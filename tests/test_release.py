"""Release consistency: version numbers agree and the changelog documents the version."""

import importlib.util
import tomllib
from pathlib import Path

import ptconcrete

ROOT = Path(__file__).resolve().parents[1]


def _notes_module():
    spec = importlib.util.spec_from_file_location("release_notes", ROOT / "packaging" / "release_notes.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_version_consistent_and_documented():
    version = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    assert ptconcrete.__version__ == version, "update src/ptconcrete/__init__.py __version__"
    notes = _notes_module().section(version, (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
    assert notes.startswith(f"# ptconcrete v{version}")
    assert "## v" not in notes.split("\n", 1)[1], "notes must not leak into the next version section"
