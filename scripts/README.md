# Verification Commands (Windows)

For Docker-based local runs, copy `compose.env.example` to `.env` first and
replace the example password and JWT secret. Those example values are for local
use only and must never be reused in a real deployment.

The compose file uses `COMPOSE_...` and `BACKEND_...` variable names on purpose
so unrelated shell environment variables do not silently override deployment
settings.

## 1) Apply migrations

From `backend/`:

```powershell
docker compose up -d postgres
.\.venv\Scripts\python.exe -m alembic -c alembic.ini upgrade head
```

## 2) Start backend

```powershell
$env:DEBUG="false"
.\.venv\Scripts\python.exe -m uvicorn main:app --port 8000
```

Or use your current interpreter if it already has deps installed.

## 3) Run smoke test

From repository root. If you need a local provisioned account first:

```powershell
docker compose --env-file compose.env.example exec -T backend python scripts/create_admin.py --email doctor@example.com --username doctor --password S3curePassw0rd1234567890123456 --full-name "Doctor Example" --user-role doctor
```

Then run:

```powershell
$env:BASE_URL="http://127.0.0.1:8000"
$env:SMOKE_EMAIL="doctor@example.com"
$env:SMOKE_PASSWORD="S3curePassw0rd1234567890123456"
backend\.venv\Scripts\python.exe scripts\smoke_test.py
```

Smoke test requires a provisioned account and validates the model workflow:
- `GET /api/v1/model-schema`
- `POST /api/v1/model-patients`
- `POST /api/v1/model-predictions`
- `GET /api/v1/model-predictions`

## 3b) Seed one demo AI walkthrough row

If you want one stable model-patient plus one persisted prediction for an
existing local account:

```powershell
cd backend
.\.venv\Scripts\python.exe scripts\seed_demo_ai_flow.py --email director@example.com --cancer-type CRC --drug FOLFOX
```

## 4) Run backend readiness verification

From repository root:

```powershell
docker compose --env-file compose.env.example exec -T backend python -m pytest tests/test_phase123_readiness.py -q
```

This runs the PostgreSQL-backed readiness test suite in `backend/tests/test_phase123_readiness.py` inside the built backend container.
SQLite is not a valid substitute for this verification path.

## Non-canonical local helpers

These scripts remain in the repository for local diagnostics only and should not
be treated as deployment or release steps:

- `backend/scripts/db_check.py`
- `backend/scripts/grant_admin.py`
- `backend/scripts/test_audit_write.py`
- `backend/scripts/test_therapy_write.py`

Canonical paths are:
- deployment: `docker compose up -d --build`
- migrations: `python -m alembic -c alembic.ini upgrade head`
- smoke verification: `backend\.venv\Scripts\python.exe scripts\smoke_test.py`
- readiness verification: `docker compose --env-file compose.env.example exec -T backend python -m pytest tests/test_phase123_readiness.py -q`
- frontend E2E: `npm run e2e`
