"""Entry point for YEFL Workbench."""
from __future__ import annotations

import sys

from .main_window import main


def run(argv=None):
    return main(argv or sys.argv)


if __name__ == "__main__":
    raise SystemExit(main())
