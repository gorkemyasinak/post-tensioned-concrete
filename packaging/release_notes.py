"""Print the CHANGELOG.md section of a version (used by CI as the GitHub release notes).

    python packaging/release_notes.py 0.2.0  > notes.md

Exits with an error if CHANGELOG.md has no "## v<version>" section, so a release can never be
published without notes.
"""

import re
import sys
from pathlib import Path


def section(version: str, text: str) -> str:
    m = re.search(rf"^## v{re.escape(version)}\b.*?$(.*?)(?=^## v|\Z)", text, re.M | re.S)
    if not m:
        raise SystemExit(f"CHANGELOG.md has no '## v{version}' section")
    title = m.group(0).splitlines()[0][3:].strip()
    return f"# ptconcrete {title}\n{m.group(1).rstrip()}\n"


if __name__ == "__main__":
    print(section(sys.argv[1], (Path(__file__).resolve().parents[1] / "CHANGELOG.md").read_text(encoding="utf-8")))
