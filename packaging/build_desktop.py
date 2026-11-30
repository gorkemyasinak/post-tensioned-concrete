"""Build the stand-alone ptconcrete desktop application with PyInstaller.

Usage (on the target operating system - PyInstaller does not cross-compile):

    pip install ".[desktop]" pyinstaller
    python packaging/build_desktop.py

Result: dist/ptconcrete-<os>.zip containing
  * Windows: ptconcrete/ptconcrete.exe (+ its _internal folder)
  * macOS:   ptconcrete.app
  * Linux:   ptconcrete/ptconcrete
"""

from __future__ import annotations

import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    system = {"Windows": "windows", "Darwin": "macos"}.get(platform.system(), "linux")
    cmd = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--name", "ptconcrete",
           "--collect-data", "ptconcrete", "--collect-submodules", "ptconcrete",
           "--hidden-import", "tkinter",
           "--distpath", str(ROOT / "dist"), "--workpath", str(ROOT / "build"),
           "--specpath", str(ROOT / "build")]
    if "--console" not in sys.argv:
        cmd.append("--windowed")
    cmd.append(str(ROOT / "packaging" / "ptconcrete_desktop.py"))
    print(" ".join(cmd))
    subprocess.run(cmd, check=True, cwd=ROOT)
    target = ROOT / "dist" / ("ptconcrete.app" if system == "macos" else "ptconcrete")
    archive = shutil.make_archive(str(ROOT / "dist" / f"ptconcrete-{system}"), "zip",
                                  root_dir=target.parent, base_dir=target.name)
    print(f"built {archive}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
