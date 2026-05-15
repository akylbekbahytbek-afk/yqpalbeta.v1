# Architecture Overview

YqpalAI is a full-stack MVP that combines:

- a React frontend
- a FastAPI backend
- a PostgreSQL database
- local packaged ML artifacts under `ml/`

## Current System Shape

### Frontend

Path: `frontend/src`

Main responsibilities:

- login/logout flow
- route protection
- role-aware navigation
- schema-driven model patient form rendering
- prediction creation, history, and detail views
- doctor/director dashboards
- admin user and audit views

Key files:

- `frontend/src/main.jsx`
- `frontend/src/App.jsx`
- `frontend/src/AuthContext.jsx`
- `frontend/src/api/client.js`
- `frontend/src/components/ProtectedRoute.jsx`

### Backend

Path: `backend/app`

Main responsibilities:

- JWT auth
- role and ownership enforcement
- database persistence
- ML inference orchestration
- analytics aggregation
- recommendation generation
- audit logging
- health/readiness checks

Key modules:

- `api/v1/`
- `services/`
- `repositories/`
- `models/`
- `schemas/`
- `core/`
- `ai/`

Entrypoint:

- `backend/main.py`

### Database

Current schema is managed by Alembic.

Migration path:

- `backend/alembic`
- `backend/alembic/versions/33d494018748_initial_schema.py`

Canonical current data path uses:

- `model_patient_profile`
- `model_prediction`
- `prediction_recommendations`

Legacy compatibility tables also exist.

### ML Runtime

Path: `ml/`

Current required runtime files:

- `ml/yqralai_models_v1.pkl`
- `ml/yqralai_model_info.json`

Current canonical inference flow reads schema metadata and models from these files directly at runtime.

## Current Role Model

There are two layers of access control.

### Business role

Stored in `user.role`:

- `doctor`
- `director`

### System roles

Stored via `role` and `user_roles`:

- `admin`
- `user`

Important:

`admin` is not a `user.role` enum value in the current implementation.

## Canonical Runtime Flow

The current MVP walkthrough is:

1. user logs in
2. frontend loads model schema
3. user creates or edits a model patient
4. user runs a model prediction
5. backend stores prediction results
6. user reviews prediction history and details
7. user may generate recommendations for a saved prediction

Canonical current route families:

- `/api/v1/model-schema`
- `/api/v1/model-patients`
- `/api/v1/model-predictions`

## Legacy Compatibility Flow

The backend also mounts older clinical-style routes:

- `/api/v1/patients`
- `/api/v1/predictions`
- `/api/v1/users` deprecated
- `/api/v1/predictions/{id}/report`

These routes still exist in code, but they are not the main MVP path and should be documented as legacy.

## Backend Request Handling

Current request flow:

1. request enters FastAPI app
2. request-id middleware assigns a request ID
3. auth dependency decodes JWT if route is protected
4. current user is reloaded from the database
5. router calls service layer
6. service layer uses repository layer and model artifacts as needed
7. standardized JSON errors are returned on failure

Current error envelope includes:

- `detail`
- `error_code`
- `request_id`

`X-Request-ID` is also returned in response headers.

## Frontend Architecture Notes

The frontend is a React SPA with:

- React Router
- Axios API client
- auth stored in `localStorage`
- route-level protection via `ProtectedRoute`
- i18n with `ru`, `en`, `kk`

Current role-aware routing:

- director sees director dashboard and doctor management
- doctor sees doctor dashboard and model workflow pages
- admin-only `/admin` route depends on system role membership

## Deployment Shape

Current repository-supported runtime shape:

### Docker Compose

Defined services:

- `postgres`
- `backend`

Backend container startup currently:

1. runs Alembic migrations
2. bootstraps reference roles
3. optionally bootstraps an admin user from env vars
4. starts uvicorn

### Frontend

No frontend container is defined in current `docker-compose.yml`.

Current local/frontend runtime is Vite-based.

## Current Limitations

- PostgreSQL is the intended canonical database
- recommendation generation depends on external OpenAI availability unless fallback path is used
- no queue or worker system is implemented for inference or recommendations
- legacy and canonical routes coexist
- frontend production serving path is not defined in current Docker setup
