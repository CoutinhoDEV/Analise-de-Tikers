PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS assets (
    asset_id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker TEXT UNIQUE,
    name TEXT,
    sector TEXT,
    subsector TEXT,
    segment TEXT,
    asset_class TEXT
);

CREATE TABLE IF NOT EXISTS analyses (
    analysis_id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_id INTEGER,
    timestamp TEXT,
    parameters_json TEXT,
    notes TEXT,
    version TEXT,
    FOREIGN KEY(asset_id) REFERENCES assets(asset_id)
);

CREATE TABLE IF NOT EXISTS metrics (
    metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER,
    metric_key TEXT,
    metric_value REAL,
    unit TEXT,
    source TEXT,
    FOREIGN KEY(analysis_id) REFERENCES analyses(analysis_id)
);

CREATE TABLE IF NOT EXISTS peer_groups (
    group_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    rules_json TEXT
);

CREATE TABLE IF NOT EXISTS audit_log (
    audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT,
    timestamp TEXT,
    payload_json TEXT
);

CREATE TABLE IF NOT EXISTS imported_files (
    fingerprint TEXT PRIMARY KEY,
    filename TEXT,
    created_at TEXT
);
