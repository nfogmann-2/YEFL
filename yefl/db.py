"""SQLite persistence for firmware catalogue and analysis results."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Iterable

from .util import json_dumps, utc_now

SCHEMA = """
CREATE TABLE IF NOT EXISTS firmware (
    id                  TEXT PRIMARY KEY,
    sha256              TEXT NOT NULL UNIQUE,
    size                INTEGER NOT NULL,
    original_paths      TEXT NOT NULL,
    original_names      TEXT NOT NULL,
    first_seen_utc      TEXT NOT NULL,
    last_seen_utc       TEXT NOT NULL,
    format              TEXT NOT NULL DEFAULT 'UNKNOWN',
    format_status       TEXT NOT NULL DEFAULT 'UNPARSED',
    ecu_family          TEXT NOT NULL DEFAULT 'Yamaha 6D3',
    hardware_revision   TEXT,
    software_revision   TEXT,
    mcu                 TEXT,
    memory_map_id       TEXT,
    analysis_status     TEXT NOT NULL DEFAULT 'CATALOGUED',
    confidence          TEXT NOT NULL DEFAULT 'UNKNOWN',
    notes               TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_firmware_size ON firmware(size);
CREATE INDEX IF NOT EXISTS idx_firmware_format ON firmware(format);

CREATE TABLE IF NOT EXISTS firmware_relation (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    firmware_a   TEXT NOT NULL,
    firmware_b   TEXT NOT NULL,
    relation     TEXT NOT NULL,
    score        REAL NOT NULL DEFAULT 0.0,
    evidence     TEXT NOT NULL DEFAULT '{}',
    created_utc  TEXT NOT NULL,
    UNIQUE(firmware_a, firmware_b, relation)
);

CREATE TABLE IF NOT EXISTS analysis_result (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    firmware_id   TEXT NOT NULL,
    kind          TEXT NOT NULL,
    payload       TEXT NOT NULL,
    confidence    TEXT NOT NULL DEFAULT 'UNKNOWN',
    created_utc   TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_analysis_firmware ON analysis_result(firmware_id, kind);

CREATE TABLE IF NOT EXISTS derivative (
    id                 TEXT PRIMARY KEY,
    parent_firmware_id TEXT NOT NULL,
    parent_sha256      TEXT NOT NULL,
    derived_path       TEXT NOT NULL,
    derived_sha256     TEXT NOT NULL,
    created_utc        TEXT NOT NULL,
    description        TEXT NOT NULL DEFAULT '',
    history            TEXT NOT NULL DEFAULT '[]'
);
CREATE INDEX IF NOT EXISTS idx_derivative_parent ON derivative(parent_firmware_id);

CREATE TABLE IF NOT EXISTS event_log (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp   TEXT NOT NULL,
    level       TEXT NOT NULL,
    component   TEXT NOT NULL,
    message     TEXT NOT NULL,
    details     TEXT NOT NULL DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS memory_map_hypothesis (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    firmware_id   TEXT NOT NULL,
    sha256        TEXT NOT NULL,
    name          TEXT NOT NULL,
    region_type   TEXT NOT NULL,
    start_address INTEGER NOT NULL,
    end_address   INTEGER NOT NULL,
    confidence    TEXT NOT NULL DEFAULT 'UNKNOWN',
    evidence      TEXT NOT NULL DEFAULT '[]',
    competing     TEXT NOT NULL DEFAULT '[]',
    parent_id     INTEGER,
    revision      INTEGER NOT NULL DEFAULT 1,
    status        TEXT NOT NULL DEFAULT 'active',
    notes         TEXT NOT NULL DEFAULT '',
    created_utc   TEXT NOT NULL,
    updated_utc   TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_map_firmware ON memory_map_hypothesis(firmware_id, status);
CREATE INDEX IF NOT EXISTS idx_map_region ON memory_map_hypothesis(region_type);
"""


class Database:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.execute("PRAGMA journal_mode = WAL")
        self.initialize()

    def initialize(self) -> None:
        self.connection.executescript(SCHEMA)
        self.connection.commit()

    def close(self) -> None:
        self.connection.close()

    def __enter__(self) -> "Database":
        return self

    def __exit__(self, exc_type: Any, exc: Any, traceback: Any) -> None:
        self.close()

    def execute(self, sql: str, params: Iterable[Any] = ()) -> sqlite3.Cursor:
        return self.connection.execute(sql, tuple(params))

    def commit(self) -> None:
        self.connection.commit()

    def log_event(self, level: str, component: str, message: str, details: dict[str, Any] | None = None) -> None:
        self.execute(
            "INSERT INTO event_log(timestamp, level, component, message, details) VALUES(?,?,?,?,?)",
            (utc_now(), level, component, message, json_dumps(details or {})),
        )
        self.commit()

    def get_firmware_by_hash(self, sha256: str) -> sqlite3.Row | None:
        return self.execute("SELECT * FROM firmware WHERE sha256 = ?", (sha256,)).fetchone()

    def get_firmware(self, firmware_id: str) -> sqlite3.Row | None:
        return self.execute("SELECT * FROM firmware WHERE id = ?", (firmware_id,)).fetchone()

    def list_firmware(self, *, format_filter: str | None = None, family: str | None = None) -> list[sqlite3.Row]:
        sql = "SELECT * FROM firmware WHERE 1=1"
        params: list[Any] = []
        if format_filter:
            sql += " AND format = ?"
            params.append(format_filter)
        if family:
            sql += " AND ecu_family = ?"
            params.append(family)
        sql += " ORDER BY id"
        return self.execute(sql, params).fetchall()

    def upsert_firmware(self, *, sha256: str, size: int, path: Path, fmt: str, family: str,
                        format_status: str = "PARSED", notes: str = "") -> str:
        now = utc_now()
        firmware_id = "FW-" + sha256[:12].upper()
        existing = self.get_firmware_by_hash(sha256)
        if existing is None:
            paths = [str(path)]
            names = [path.name]
            self.execute(
                """INSERT INTO firmware(
                       id, sha256, size, original_paths, original_names,
                       first_seen_utc, last_seen_utc, format, format_status,
                       ecu_family, notes)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                (firmware_id, sha256, size, json_dumps(paths), json_dumps(names),
                 now, now, fmt, format_status, family, notes),
            )
        else:
            firmware_id = existing["id"]
            paths = _load_list(existing["original_paths"])
            names = _load_list(existing["original_names"])
            if str(path) not in paths:
                paths.append(str(path))
            if path.name not in names:
                names.append(path.name)
            self.execute(
                """UPDATE firmware SET
                       last_seen_utc=?, original_paths=?, original_names=?,
                       format=?, format_status=?, ecu_family=?, notes=?
                   WHERE id=?""",
                (now, json_dumps(paths), json_dumps(names), fmt, format_status, family, notes, firmware_id),
            )
        self.commit()
        return firmware_id

    def add_relation(self, firmware_a: str, firmware_b: str, relation: str,
                     score: float, evidence: dict[str, Any]) -> None:
        self.execute(
            """INSERT INTO firmware_relation(firmware_a, firmware_b, relation, score, evidence, created_utc)
               VALUES(?,?,?,?,?,?)
               ON CONFLICT(firmware_a, firmware_b, relation) DO UPDATE SET
                   score=excluded.score, evidence=excluded.evidence, created_utc=excluded.created_utc""",
            (firmware_a, firmware_b, relation, score, json_dumps(evidence), utc_now()),
        )
        self.commit()

    def list_relations(self, relation: str | None = None) -> list[sqlite3.Row]:
        sql = "SELECT * FROM firmware_relation WHERE 1=1"
        params: list[Any] = []
        if relation:
            sql += " AND relation = ?"
            params.append(relation)
        sql += " ORDER BY score DESC, id"
        return self.execute(sql, params).fetchall()

    def add_analysis(self, firmware_id: str, kind: str, payload: dict[str, Any],
                     confidence: str = "UNKNOWN") -> int:
        cursor = self.execute(
            "INSERT INTO analysis_result(firmware_id, kind, payload, confidence, created_utc) VALUES(?,?,?,?,?)",
            (firmware_id, kind, json_dumps(payload), confidence, utc_now()),
        )
        self.commit()
        return int(cursor.lastrowid)

    def latest_analysis(self, firmware_id: str, kind: str) -> dict[str, Any] | None:
        row = self.execute(
            """SELECT payload FROM analysis_result
               WHERE firmware_id=? AND kind=? ORDER BY id DESC LIMIT 1""",
            (firmware_id, kind),
        ).fetchone()
        return _load_json(row["payload"]) if row else None

    def add_derivative(self, *, parent_firmware_id: str, parent_sha256: str, derived_path: Path,
                       derived_sha256: str, description: str = "",
                       history: list[dict[str, Any]] | None = None) -> str:
        import hashlib

        raw = f"{parent_sha256}:{derived_sha256}:{derived_path}".encode("utf-8")
        derivative_id = "DER-" + hashlib.sha256(raw).hexdigest()[:12].upper()
        self.execute(
            """INSERT INTO derivative(id, parent_firmware_id, parent_sha256, derived_path,
                                      derived_sha256, created_utc, description, history)
               VALUES(?,?,?,?,?,?,?,?)
               ON CONFLICT(id) DO UPDATE SET description=excluded.description, history=excluded.history""",
            (derivative_id, parent_firmware_id, parent_sha256, str(derived_path), derived_sha256,
             utc_now(), description, json_dumps(history or [])),
        )
        self.commit()
        return derivative_id

    def get_derivative(self, derivative_id: str) -> sqlite3.Row | None:
        return self.execute("SELECT * FROM derivative WHERE id=?", (derivative_id,)).fetchone()

    def list_derivatives(self, parent_firmware_id: str | None = None) -> list[sqlite3.Row]:
        sql = "SELECT * FROM derivative WHERE 1=1"
        params: list[Any] = []
        if parent_firmware_id:
            sql += " AND parent_firmware_id=?"
            params.append(parent_firmware_id)
        return self.execute(sql + " ORDER BY created_utc DESC", params).fetchall()


def _load_list(value: str) -> list[Any]:
    import json

    loaded = json.loads(value)
    return loaded if isinstance(loaded, list) else [loaded]


def _load_json(value: str) -> dict[str, Any]:
    import json

    loaded = json.loads(value)
    return loaded if isinstance(loaded, dict) else {"value": loaded}
