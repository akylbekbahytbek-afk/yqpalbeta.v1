# YqpalAI

YqpalAI is a clinical decision-support MVP with:
- FastAPI backend (JWT auth, RBAC, schema-driven model patient/prediction APIs)
- React frontend (real routed pages)
- PostgreSQL + Alembic migrations
- Integrated ML inference using provided model files in `ml/`

## Current ML integration

The backend prediction endpoint uses:
- `ml/yqralai_models_v1.pkl`
- `ml/yqralai_model_info.json`

Prediction output is neutral response probability per selected drug (no best-therapy ranking text).

## Demo run (model-only API)

1. Start PostgreSQL and apply migrations:

```powershell
docker compose up -d postgres
cd backend
$env:DEBUG="false"
.\.venv\Scripts\python.exe -m alembic -c alembic.ini upgrade head
```

2. Start backend:

```powershell
cd backend
$env:DEBUG="false"
.\.venv\Scripts\python.exe -m uvicorn main:app --port 8000
```

3. Start frontend:

```powershell
cd frontend
$env:VITE_API_BASE_URL="http://127.0.0.1:8000"
..\.node\node-v18.18.1-win-x64\npm.cmd run dev
```

4. Run smoke:

```powershell
$env:SMOKE_EMAIL="doctor@example.com"
$env:SMOKE_PASSWORD="your-password"
$env:BASE_URL="http://127.0.0.1:8000"
python scripts\smoke_test.py
```

## How schema drives UI

- Frontend loads cancer types from `GET /api/v1/model-schema/cancer-types`.
- After selecting cancer type, frontend loads per-cancer config from `GET /api/v1/model-schema/{cancer_type}`.
- Form renders only `input_features` from that JSON:
  - Clinical: `clinical_features`
  - Immune: features containing `quanTIseq`
  - Genes: remaining non-clinical features (binary).
- Backend rejects unknown feature keys, so UI and backend stay aligned to the same JSON source of truth.

## Missing features handling

- Prediction uses `features_required` per selected drug from `yqralai_model_info.json`.
- If a required feature is absent in patient profile, backend safely defaults it to `0.0`.
- Response returns `missing_required_features` per drug for transparency.

## Clean demo data notes

- Wipe model rows only:
```sql
DELETE FROM model_prediction;
DELETE FROM model_patient_profile;
```
- Do not delete auth tables (`user`, `role`, `user_roles`).

## Stack

- Backend: FastAPI, SQLAlchemy, Alembic, Pydantic, PyJWT, Passlib
- Frontend: React, Vite, React Router, Axios
- Database: PostgreSQL
- Infra: Docker Compose (backend + PostgreSQL)

## User Provisioning Flow

1. First ADMIN is created via CLI:
   `python backend/scripts/create_admin.py --email ... --username ... --password ... --full-name ...`
2. ADMIN creates DIRECTOR accounts.
3. DIRECTOR creates DOCTOR accounts.
4. DOCTOR logs in and uses:
   - Model Patients
   - Model Predictions
   - Prediction History

Public registration is disabled.

## Project structure

```text
YqpalAI/
  backend/      # API, services, repositories, models, ai integration
  frontend/     # React app
  ml/           # model files used by backend inference
  docs/         # canonical supplemental docs and specs
  scripts/      # smoke and verification scripts
```

## Documentation

- Canonical project guide: [README](README.md)
- Supplemental docs index: [docs/README.md](docs/README.md)
- Architecture overview: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- Demo and defense guide: [docs/DEMO_DEFENSE_GUIDE.md](docs/DEMO_DEFENSE_GUIDE.md)
- API reference: [docs/API.md](docs/API.md)
- Security notes: [docs/SECURITY.md](docs/SECURITY.md)
- Director provisioning guide: [docs/DIRECTOR_SETUP_GUIDE.md](docs/DIRECTOR_SETUP_GUIDE.md)
- Analytics reference: [docs/ANALYTICS_ENDPOINTS.md](docs/ANALYTICS_ENDPOINTS.md)
- MVP spec: [docs/YqpalAI_MVP_SPEC_v1.0.md](docs/YqpalAI_MVP_SPEC_v1.0.md)

## Quick start (Windows)

1. Prepare local Docker env values:

```powershell
Copy-Item compose.env.example .env
```

The checked-in `compose.env.example` file contains local-only example values.
Do not reuse those values in any shared or real deployment.
The repository's tracked `.env` file is a placeholder template only and must be
replaced with local values before `docker compose up -d --build`.
If you change `COMPOSE_POSTGRES_PASSWORD` after Docker has already initialized
the `postgres_data` volume, Postgres will keep using the old password stored in
that volume. In that case either keep the env file aligned with the existing
volume or recreate the volume explicitly before expecting a clean startup.

2. Start backend stack:

```powershell
docker compose up -d --build
```

3. Or, if running backend outside Docker, start Postgres and apply DB migrations:

```powershell
docker compose up -d postgres
cd backend
$env:DEBUG="false"
.\.venv\Scripts\python.exe -m alembic -c alembic.ini upgrade head
```

4. Start backend:

```powershell
cd backend
$env:DEBUG="false"
.\.venv\Scripts\python.exe -m uvicorn main:app --port 8000
```

5. Start frontend (new terminal):

```powershell
cd frontend
$env:Path = "c:\Users\nazar\YqpalAI\.node\node-v18.18.1-win-x64;" + $env:Path
..\.node\node-v18.18.1-win-x64\npm.cmd install
$env:VITE_API_BASE_URL="http://127.0.0.1:8000"
..\.node\node-v18.18.1-win-x64\npm.cmd run dev
```

## Smoke test

From repo root (backend must be running). If you need a local provisioned account first:

```powershell
docker compose --env-file compose.env.example exec -T backend python scripts/create_admin.py --email doctor@example.com --username doctor --password <local-demo-password> --full-name "Doctor Example" --user-role doctor
```

Then run:

```powershell
$env:SMOKE_EMAIL="doctor@example.com"
$env:SMOKE_PASSWORD="<local-demo-password>"
$env:BASE_URL="http://127.0.0.1:8000"
backend\.venv\Scripts\python.exe scripts\smoke_test.py
```

## Verification

Backend readiness verification uses PostgreSQL, not SQLite:

```powershell
docker compose --env-file compose.env.example exec -T backend python -m pytest tests/test_phase123_readiness.py -q
```

Frontend E2E verification:

```powershell
cd frontend
$env:Path = "c:\Users\nazar\YqpalAI\.node\node-v18.18.1-win-x64;" + $env:Path
..\.node\node-v18.18.1-win-x64\npm.cmd install
..\.node\node-v18.18.1-win-x64\npm.cmd run build
..\.node\node-v18.18.1-win-x64\npm.cmd run e2e
```

## Notes

- Backend now requires `DATABASE_URL` and a unique 32+ character `JWT_SECRET` from environment or `backend/.env`.
- `docker-compose.yml` no longer ships acceptable deployment secrets. For local Docker use, copy `compose.env.example` to `.env` and replace the example password and JWT secret before starting the stack.
- The tracked repo-root `.env` now contains placeholders only. Treat it as a local template, not a source-controlled secret store.
- Real deployments must inject these values externally and must never reuse the example values from `compose.env.example`:
  - `COMPOSE_POSTGRES_PASSWORD`
  - `BACKEND_DATABASE_URL`
  - `BACKEND_JWT_SECRET`
  - `BACKEND_OPENAI_API_KEY` if recommendation features are enabled
- Docker Compose startup assumes the `BACKEND_DATABASE_URL` credentials still
  match the existing `postgres_data` volume. If they do not, backend startup
  will fail during Alembic until the credentials or volume are reconciled.
- The compose file intentionally uses `COMPOSE_...` and `BACKEND_...` variable names so unrelated shell variables like `DEBUG` or `DATABASE_URL` do not silently override deployment settings.
- Frontend no longer falls back to a localhost API URL in production builds; set `VITE_API_BASE_URL` explicitly when frontend and backend are not served from the same origin.
- Backend startup is now read-only. Reference data bootstrap must be run explicitly, for example with `python backend/scripts/bootstrap_reference_data.py` or via `backend/scripts/create_admin.py`.
- Canonical database initialization is Alembic migrations. `init_db.py` and `setup.py` remain local dev helpers only and should not be used for production-like setup.
- Health endpoints:
  `GET /health/live` for liveness, `GET /health/ready` for readiness, and `GET /health` as a readiness alias.
- Production-like verification should use PostgreSQL. This project's migrations and several models use PostgreSQL-specific JSONB fields, so SQLite is not treated as equivalent for readiness verification.
- The canonical release-gate backend readiness check runs inside the built backend container so it uses the same pinned runtime and dependencies as the deployed service.
- If backend fails to start, check `backend/.env` and ensure `DEBUG` is `true` or `false` (not `release`).
- Swagger docs: `http://127.0.0.1:8000/docs`
- Active frontend workflow routes: `/model-patients`, `/model-predictions`
