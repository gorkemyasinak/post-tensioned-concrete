"""Build the stand-alone ptconcrete desktop application with PyInstaller.

Usage (on the target operating system - PyInstaller does not cross-compile):

    pip install ".[desktop]" pyinstaller
    python packaging/build_desktop.py

Result: dist/ptconcrete-<os>.zip containing
  * Windows: ptconcrete/ptconcrete.exe (+ its _internal folder)
  * macOS:   ptconcrete.app
  * Linux:   ptconcrete/ptconcrete

Options:
  --console   keep a console window (shows start-up errors while debugging a build)
  --no-zip    build the program folder only

After building, check the program with
  dist/ptconcrete/ptconcrete.exe --self-test      engine and bundled files, no window
  dist/ptconcrete/ptconcrete.exe --window-test    opens the window and checks that it responds
(both write their result to ptconcrete_desktop.log in the temporary folder).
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
    if system == "windows":        # program icon (packaging/make_icon.py draws it)
        cmd += ["--icon", str(ROOT / "packaging" / "ptconcrete.ico")]
    if "--console" not in sys.argv:
        cmd.append("--windowed")
    cmd.append(str(ROOT / "packaging" / "ptconcrete_desktop.py"))
    print(" ".join(cmd))
    subprocess.run(cmd, check=True, cwd=ROOT)
    target = ROOT / "dist" / ("ptconcrete.app" if system == "macos" else "ptconcrete")
    if "--no-zip" in sys.argv:
        print(f"built {target}")
        return 0
    archive = shutil.make_archive(str(ROOT / "dist" / f"ptconcrete-{system}"), "zip",
                                  root_dir=target.parent, base_dir=target.name)
    print(f"built {archive}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
