CREATE TABLE assets (
    asset_id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    sector TEXT NOT NULL,
    subsector TEXT NOT NULL,
    segment TEXT NOT NULL,
    asset_class TEXT NOT NULL
);

CREATE TABLE analyses (
    analysis_id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_id INTEGER NOT NULL,
    timestamp TEXT NOT NULL,
    parameters_json TEXT NOT NULL,
    notes TEXT,
    version TEXT NOT NULL,
    FOREIGN KEY (asset_id) REFERENCES assets(asset_id)
);

CREATE TABLE metrics (
    metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER NOT NULL,
    metric_key TEXT NOT NULL,
    metric_value REAL,
    unit TEXT,
    source TEXT,
    FOREIGN KEY (analysis_id) REFERENCES analyses(analysis_id)
);

CREATE TABLE peer_groups (
    peer_group_id INTEGER PRIMARY KEY AUTOINCREMENT,
    sector TEXT NOT NULL,
    subsector TEXT,
    asset_class TEXT NOT NULL,
    description TEXT
);

CREATE TABLE audit_log (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    payload_json TEXT NOT NULL
);

CREATE TABLE imported_files (
    fingerprint TEXT PRIMARY KEY,
    filename TEXT NOT NULL,
    created_at TEXT NOT NULL
);
