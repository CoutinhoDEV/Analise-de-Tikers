"""Constantes da aplicação."""

from __future__ import annotations

from pathlib import Path

APP_VERSION = "0.1.0"
BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "data" / "analises.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"
REPORTS_DIR = BASE_DIR / "output" / "reports"
