"""Persistência local usando SQLite."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional

from core.constants import DB_PATH, SCHEMA_PATH


def _connect() -> sqlite3.Connection:
    return sqlite3.connect(DB_PATH)


def init_db() -> None:
    with _connect() as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))


def upsert_asset(asset: Dict[str, str]) -> int:
    with _connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO assets (ticker, name, sector, subsector, segment, asset_class)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(ticker) DO UPDATE SET
              name=excluded.name,
              sector=excluded.sector,
              subsector=excluded.subsector,
              segment=excluded.segment,
              asset_class=excluded.asset_class
            """,
            (
                asset.get("ticker"),
                asset.get("name"),
                asset.get("sector"),
                asset.get("subsector"),
                asset.get("segment"),
                asset.get("asset_class"),
            ),
        )
        asset_id = cursor.lastrowid
        if asset_id == 0:
            asset_id = conn.execute(
                "SELECT asset_id FROM assets WHERE ticker = ?", (asset.get("ticker"),)
            ).fetchone()[0]
        return int(asset_id)


def insert_analysis(asset_id: int, parameters: Dict[str, object], notes: str, version: str) -> int:
    with _connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO analyses (asset_id, timestamp, parameters_json, notes, version)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                asset_id,
                datetime.utcnow().isoformat(),
                json.dumps(parameters, ensure_ascii=False),
                notes,
                version,
            ),
        )
        return int(cursor.lastrowid)


def insert_metrics(analysis_id: int, metrics: Dict[str, Optional[float]]) -> None:
    with _connect() as conn:
        for key, value in metrics.items():
            conn.execute(
                """
                INSERT INTO metrics (analysis_id, metric_key, metric_value, unit, source)
                VALUES (?, ?, ?, ?, ?)
                """,
                (analysis_id, key, value, "", "user"),
            )


def add_audit_log(event_type: str, payload: Dict[str, object]) -> None:
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO audit_log (event_type, timestamp, payload_json)
            VALUES (?, ?, ?)
            """,
            (event_type, datetime.utcnow().isoformat(), json.dumps(payload, ensure_ascii=False)),
        )


def list_assets() -> List[Dict[str, str]]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT asset_id, ticker, name, sector, subsector, segment, asset_class FROM assets"
        ).fetchall()
    return [
        {
            "asset_id": row[0],
            "ticker": row[1],
            "name": row[2],
            "sector": row[3],
            "subsector": row[4],
            "segment": row[5],
            "asset_class": row[6],
        }
        for row in rows
    ]


def get_latest_metrics_by_sector(sector: str, subsector: str) -> List[Dict[str, Optional[float]]]:
    query = """
        SELECT a.ticker, a.sector, a.subsector, m.metric_key, m.metric_value
        FROM assets a
        JOIN analyses an ON an.asset_id = a.asset_id
        JOIN metrics m ON m.analysis_id = an.analysis_id
        WHERE an.timestamp = (
            SELECT MAX(timestamp) FROM analyses WHERE asset_id = a.asset_id
        ) AND a.sector = ?
    """
    with _connect() as conn:
        rows = conn.execute(query, (sector,)).fetchall()
    aggregated: Dict[str, Dict[str, Optional[float]]] = {}
    for ticker, sec, sub, key, value in rows:
        if subsector and sub != subsector:
            continue
        entry = aggregated.setdefault(ticker, {"ticker": ticker, "sector": sec, "subsector": sub})
        entry[key] = value
    return list(aggregated.values())


def save_imported_file(fingerprint: str, filename: str) -> None:
    with _connect() as conn:
        conn.execute(
            """INSERT OR IGNORE INTO imported_files (fingerprint, filename, created_at)
            VALUES (?, ?, ?)""",
            (fingerprint, filename, datetime.utcnow().isoformat()),
        )


def list_imported_fingerprints() -> List[str]:
    with _connect() as conn:
        rows = conn.execute("SELECT fingerprint FROM imported_files").fetchall()
    return [row[0] for row in rows]
