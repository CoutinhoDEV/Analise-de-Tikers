"""Constantes globais do projeto."""

from __future__ import annotations

from pathlib import Path

APP_VERSION = "1.0.0"
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
REPORTS_DIR = OUTPUT_DIR / "reports"
DB_PATH = BASE_DIR / "local.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"

REPORTS_DIR.mkdir(parents=True, exist_ok=True)
