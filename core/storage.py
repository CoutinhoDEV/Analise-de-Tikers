"""Persistência em SQLite e auditoria."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from core.constants import DB_PATH, SCHEMA_PATH


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database() -> None:
    if not DB_PATH.exists():
        schema = SCHEMA_PATH.read_text(encoding="utf-8")
        with get_connection() as conn:
            conn.executescript(schema)
    else:
        with get_connection() as conn:
            ensure_imported_files_table(conn)


def ensure_imported_files_table(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS imported_files (
            fingerprint TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """
    )


def insert_asset(conn: sqlite3.Connection, asset: Dict[str, Any]) -> int:
    cursor = conn.execute(
        """
        INSERT INTO assets (ticker, name, sector, subsector, segment, asset_class)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            asset["ticker"],
            asset["name"],
            asset["sector"],
            asset["subsector"],
            asset["segment"],
            asset["asset_class"],
        ),
    )
    return int(cursor.lastrowid)


def find_asset(conn: sqlite3.Connection, ticker: str) -> Optional[int]:
    cursor = conn.execute("SELECT asset_id FROM assets WHERE ticker = ?", (ticker,))
    row = cursor.fetchone()
    return int(row["asset_id"]) if row else None


def insert_analysis(
    conn: sqlite3.Connection,
    asset_id: int,
    parameters: Dict[str, Any],
    notes: str,
    version: str,
) -> int:
    timestamp = datetime.utcnow().isoformat()
    cursor = conn.execute(
        """
        INSERT INTO analyses (asset_id, timestamp, parameters_json, notes, version)
        VALUES (?, ?, ?, ?, ?)
        """,
        (asset_id, timestamp, json.dumps(parameters, ensure_ascii=False), notes, version),
    )
    return int(cursor.lastrowid)


def insert_metrics(conn: sqlite3.Connection, analysis_id: int, metrics: Iterable[Dict[str, Any]]) -> None:
    conn.executemany(
        """
        INSERT INTO metrics (analysis_id, metric_key, metric_value, unit, source)
        VALUES (?, ?, ?, ?, ?)
        """,
        [
            (
                analysis_id,
                metric["metric_key"],
                metric.get("metric_value"),
                metric.get("unit", ""),
                metric.get("source", "manual"),
            )
            for metric in metrics
        ],
    )


def log_event(conn: sqlite3.Connection, event_type: str, payload: Dict[str, Any]) -> None:
    timestamp = datetime.utcnow().isoformat()
    conn.execute(
        "INSERT INTO audit_log (event_type, timestamp, payload_json) VALUES (?, ?, ?)",
        (event_type, timestamp, json.dumps(payload, ensure_ascii=False)),
    )


def add_imported_file(conn: sqlite3.Connection, fingerprint: str, filename: str) -> None:
    timestamp = datetime.utcnow().isoformat()
    conn.execute(
        "INSERT OR IGNORE INTO imported_files (fingerprint, filename, created_at) VALUES (?, ?, ?)",
        (fingerprint, filename, timestamp),
    )


def load_imported_files(conn: sqlite3.Connection) -> List[str]:
    cursor = conn.execute("SELECT fingerprint FROM imported_files")
    return [row["fingerprint"] for row in cursor.fetchall()]


def clear_imported_files(conn: sqlite3.Connection) -> None:
    conn.execute("DELETE FROM imported_files")


def list_analyses(conn: sqlite3.Connection) -> List[sqlite3.Row]:
    cursor = conn.execute(
        """
        SELECT analyses.analysis_id, analyses.timestamp, assets.ticker, assets.name, assets.sector,
               assets.subsector, assets.segment, assets.asset_class
        FROM analyses
        JOIN assets ON analyses.asset_id = assets.asset_id
        ORDER BY analyses.timestamp DESC
        """
    )
    return cursor.fetchall()


def load_metrics(conn: sqlite3.Connection, analysis_id: int) -> List[sqlite3.Row]:
    cursor = conn.execute(
        "SELECT metric_key, metric_value, unit, source FROM metrics WHERE analysis_id = ?",
        (analysis_id,),
    )
    return cursor.fetchall()
