from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "yefl.db"
WORKSPACE_DIR = PROJECT_ROOT / "workspace"
IMPORTED_DIR = WORKSPACE_DIR / "imported"
MODIFIED_DIR = WORKSPACE_DIR / "modified"
EXPORTS_DIR = WORKSPACE_DIR / "exports"
TRACES_DIR = WORKSPACE_DIR / "traces"
REPORTS_DIR = WORKSPACE_DIR / "reports"
RESEARCH_DIR = PROJECT_ROOT / "research"
SYNTHETIC_DIR = PROJECT_ROOT / "synthetic_firmware"

# User-provided protected source corpus. Never write here.
SOURCE_CORPUS = Path(r"C:\Users\NFogmann\Documents\DUMPS")

ALL_DIRS = (
    DATA_DIR,
    WORKSPACE_DIR,
    IMPORTED_DIR,
    MODIFIED_DIR,
    EXPORTS_DIR,
    TRACES_DIR,
    REPORTS_DIR,
    RESEARCH_DIR,
    SYNTHETIC_DIR,
)


def ensure_project_dirs() -> None:
    for directory in ALL_DIRS:
        directory.mkdir(parents=True, exist_ok=True)
