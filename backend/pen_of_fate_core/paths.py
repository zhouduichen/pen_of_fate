"""Runtime paths for local data, exports, and the SQLite database."""
from __future__ import annotations

import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.environ.get("PEN_OF_FATE_DATA_DIR", BACKEND_DIR)).resolve()
PROJECTS_DIR = Path(os.environ.get("PEN_OF_FATE_PROJECTS_DIR", DATA_DIR / "projects")).resolve()
EXPORTS_DIR = Path(os.environ.get("PEN_OF_FATE_EXPORTS_DIR", DATA_DIR / "exports")).resolve()
DATABASE_PATH = Path(os.environ.get("PEN_OF_FATE_DB_PATH", DATA_DIR / "pen_of_fate.sqlite")).resolve()

PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
