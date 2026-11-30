"""Entry script for the PyInstaller build of the ptconcrete desktop application."""

import sys

from ptconcrete.desktop import main

if __name__ == "__main__":
    sys.exit(main())
