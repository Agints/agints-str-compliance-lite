# Agints STR Compliance Lite

**Open-source municipal short-term rental permit & Hotel Occupancy Tax (HOT) compliance sandbox (Apache 2.0)** by GESHA LLC (d/b/a [Agints.com](https://agints.com)).

Agints STR Compliance Lite provides a lightweight, self-hosted FastAPI + SQLite STR permit registry, code-violation logger, HOT tax remittance tracker, and formula-safe CSV exporter seeded with synthetic parcels for the fictional **City of Meadowbrook**.

---

## Core Capabilities (Lite Edition)

1. **STR Permit & Zoning Registry**: Register and search Short-Term Rental permits by zoning district, status (`ACTIVE`, `RENEWAL_DUE`, `VIOLATION`, `REVOKED`), or parcel ID.
2. **Code-Violation & Citation Logging**: Record citizen complaints or code citations and automatically flag the permit status.
3. **HOT Tax Variance Check**: Compare reported gross receipts against remitted Hotel Occupancy Tax (default 9% municipal rate).
4. **Sanitized CSV Export**: Export permits and tax status in RFC 4180 CSV with spreadsheet formula-injection neutralization.
5. **REST API & OpenAPI Docs**: Built-in `GET /health` probe and interactive Swagger UI at `/docs`.

---

## Quickstart

```bash
docker compose up --build
```

Open [http://localhost:8000](http://localhost:8000) for the web UI and [http://localhost:8000/docs](http://localhost:8000/docs) for OpenAPI docs.

### Run Locally & Test

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -v
uvicorn server:app --host 127.0.0.1 --port 8000 --reload
```

---

## STR Compliance Lite vs. Agints Enterprise Municipal Edition

| Capability | STR Compliance Lite (Apache 2.0) | Agints Enterprise Municipal Edition |
| :--- | :--- | :--- |
| STR Permit Registry & Violation Logger | Included (SQLite) | Included (PostgreSQL 16 + GIS parcel boundary validation) |
| HOT Tax Remittance & Variance Tracking | Basic 9% calculator | Multi-rate municipal/state HOT ledger + SAQ-A online portal |
| Automated Notices & Escalation | Manual status update | Automated certified notice PDFs, 24/7 hotline & court packets |
| Agency SSO, RBAC & Hash-Chained Audit | Local sandbox only | Entra ID / Okta SAML 2.0, code-officer mobile & SHA-256 audit |
| Closed-Loop Ordinance AI Assistant | Not included | Included (0% egress enclave + Admin web-grounding toggle) |

Need full municipal STR compliance & HOT tax recovery with $0/seat flat licensing? Visit [https://agints.com/products/](https://agints.com/products/) or email **info@agints.com**.

---

## License

Licensed under the **Apache License, Version 2.0**. See [LICENSE](./LICENSE).
