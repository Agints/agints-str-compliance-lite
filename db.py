"""SQLite persistence for Agints STR Compliance Lite."""

from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DB_PATH = Path(os.environ.get("STR_DB_PATH", "str_compliance_lite.db"))
HOT_RATE = 0.09

SEED_PERMITS = [
    ("STR-2026-101", "PARCEL-4410-A", "114 Cedar Lane", "ENTERTAINMENT", "ACTIVE", 48000.0, 4320.0, 0),
    ("STR-2026-102", "PARCEL-4418-B", "228 Oak Ridge Dr", "MIXED_USE", "RENEWAL_DUE", 32000.0, 2880.0, 0),
    ("STR-2026-103", "PARCEL-5102-C", "809 Maple Ave", "RESIDENTIAL_BUFFER", "VIOLATION", 26000.0, 1800.0, 2),
]


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS str_permits (
                permit_no TEXT PRIMARY KEY,
                parcel_id TEXT NOT NULL,
                address TEXT NOT NULL,
                zoning_zone TEXT NOT NULL,
                status TEXT NOT NULL,
                gross_receipts_usd REAL NOT NULL DEFAULT 0,
                hot_remitted_usd REAL NOT NULL DEFAULT 0,
                violations INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT NOT NULL
            )
            """
        )
        now = datetime.now(timezone.utc).isoformat()
        for row in SEED_PERMITS:
            conn.execute(
                """
                INSERT OR IGNORE INTO str_permits
                (permit_no, parcel_id, address, zoning_zone, status, gross_receipts_usd, hot_remitted_usd, violations, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (*row, now),
            )


def _enrich(r: sqlite3.Row) -> dict[str, Any]:
    d = dict(r)
    expected = round(d["gross_receipts_usd"] * HOT_RATE, 2)
    d["hot_expected_usd"] = expected
    d["hot_variance_usd"] = round(expected - d["hot_remitted_usd"], 2)
    return d


def list_permits(status: str = "", q: str = "") -> list[dict[str, Any]]:
    sql = "SELECT * FROM str_permits WHERE 1=1"
    params: list[Any] = []
    if status:
        sql += " AND status = ?"
        params.append(status)
    if q.strip():
        sql += " AND (permit_no LIKE ? OR parcel_id LIKE ? OR address LIKE ?)"
        like = f"%{q.strip()}%"
        params.extend([like, like, like])
    sql += " ORDER BY permit_no"
    with get_conn() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [_enrich(r) for r in rows]


def create_permit(permit_no: str, parcel_id: str, address: str, zoning_zone: str, gross_receipts_usd: float, hot_remitted_usd: float) -> dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO str_permits (permit_no, parcel_id, address, zoning_zone, status, gross_receipts_usd, hot_remitted_usd, violations, updated_at)
            VALUES (?, ?, ?, ?, 'ACTIVE', ?, ?, 0, ?)
            """,
            (permit_no, parcel_id, address, zoning_zone, gross_receipts_usd, hot_remitted_usd, now),
        )
        row = conn.execute("SELECT * FROM str_permits WHERE permit_no = ?", (permit_no,)).fetchone()
    return _enrich(row)


def log_violation(permit_no: str) -> dict[str, Any] | None:
    now = datetime.now(timezone.utc).isoformat()
    with get_conn() as conn:
        cur = conn.execute(
            "UPDATE str_permits SET violations = violations + 1, status = 'VIOLATION', updated_at = ? WHERE permit_no = ?",
            (now, permit_no),
        )
        if cur.rowcount == 0:
            return None
        row = conn.execute("SELECT * FROM str_permits WHERE permit_no = ?", (permit_no,)).fetchone()
    return _enrich(row)
