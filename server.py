"""FastAPI application for Agints STR Compliance Lite (Apache 2.0)."""

from __future__ import annotations

import csv
import io
import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field

import db

WEB_DIR = Path(__file__).parent / "web"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    db.init_db()
    yield


app = FastAPI(
    title="Agints STR Compliance Lite",
    description="Open-source municipal Short-Term Rental permit & HOT tax compliance sandbox (Apache 2.0) by Agints.com.",
    version="1.0.0",
    lifespan=lifespan,
)


class CreatePermitReq(BaseModel):
    permit_no: str = Field(..., min_length=3, max_length=32)
    parcel_id: str = Field(..., min_length=3, max_length=40)
    address: str = Field(..., min_length=3, max_length=160)
    zoning_zone: str = Field(default="ENTERTAINMENT", max_length=40)
    gross_receipts_usd: float = Field(ge=0, default=0.0)
    hot_remitted_usd: float = Field(ge=0, default=0.0)


def _csv_safe(val: Any) -> str:
    s = str(val if val is not None else "")
    return "'" + s if s and s[0] in ("=", "+", "-", "@", "\t", "\r") else s


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(WEB_DIR / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    db.init_db()
    return {"status": "ok", "service": "agints-str-compliance-lite"}


@app.get("/api/permits")
def api_list_permits(status: str = Query(default=""), q: str = Query(default="", max_length=80)) -> dict[str, Any]:
    rows = db.list_permits(status=status, q=q)
    return {
        "permits": rows,
        "hot_variance_total_usd": round(sum(r["hot_variance_usd"] for r in rows), 2),
    }


@app.post("/api/permits", status_code=201)
def api_create_permit(req: CreatePermitReq) -> dict[str, Any]:
    try:
        return db.create_permit(
            req.permit_no, req.parcel_id, req.address,
            req.zoning_zone, req.gross_receipts_usd, req.hot_remitted_usd,
        )
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail=f"Permit '{req.permit_no}' already exists")


@app.post("/api/permits/{permit_no}/violation")
def api_log_violation(permit_no: str) -> dict[str, Any]:
    updated = db.log_violation(permit_no)
    if not updated:
        raise HTTPException(status_code=404, detail=f"Permit '{permit_no}' not found")
    return updated


@app.get("/api/export/permits.csv")
def api_export_csv() -> Response:
    rows = db.list_permits()
    buf = io.StringIO()
    w = csv.writer(buf)
    cols = ["permit_no", "parcel_id", "address", "zoning_zone", "status", "gross_receipts_usd", "hot_expected_usd", "hot_remitted_usd", "hot_variance_usd", "violations"]
    w.writerow(cols)
    for r in rows:
        w.writerow([_csv_safe(r[k]) for k in cols])
    return Response(
        content=buf.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="str-permits.csv"'},
    )
