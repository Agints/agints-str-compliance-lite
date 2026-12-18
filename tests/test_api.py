from __future__ import annotations
import os, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ["STR_DB_PATH"] = str(Path(tempfile.gettempdir()) / "test_str_lite.db")
from fastapi.testclient import TestClient
import db
from server import app

client = TestClient(app)

def setup_module() -> None:
    if db.DB_PATH.exists():
        db.DB_PATH.unlink()
    db.init_db()

def test_health() -> None:
    assert client.get("/health").json()["status"] == "ok"

def test_list_permits_and_hot_variance() -> None:
    r = client.get("/api/permits")
    assert r.status_code == 200
    assert r.json()["hot_variance_total_usd"] == 540.0

def test_create_permit_and_log_violation() -> None:
    r = client.post("/api/permits", json={"permit_no": "STR-TEST-1", "parcel_id": "P-99", "address": "12 Pine St", "gross_receipts_usd": 10000, "hot_remitted_usd": 900})
    assert r.status_code == 201
    v = client.post("/api/permits/STR-TEST-1/violation")
    assert v.status_code == 200
    assert v.json()["status"] == "VIOLATION"
    assert v.json()["violations"] == 1

def test_csv_formula_neutralization() -> None:
    client.post("/api/permits", json={"permit_no": "STR-CSV-1", "parcel_id": "P-CSV", "address": "=SUM(1,1)", "gross_receipts_usd": 1000, "hot_remitted_usd": 90})
    r = client.get("/api/export/permits.csv")
    assert r.status_code == 200
    assert "'=SUM(1,1)" in r.text
