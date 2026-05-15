# YqpalAI MVP Specification v1.0

## Status

This document is the current MVP scope summary for the repository as it exists
today. It is intentionally narrower than a production clinical platform and
should be read together with [README](../README.md), [API](API.md), and
[Architecture](ARCHITECTURE.md).

## Product Goal

YqpalAI is a demo/MVP clinical decision-support web application that:

- authenticates provisioned users
- enforces role-based access control
- stores structured model-oriented patient profiles
- runs backend-served ML inference using bundled artifacts
- saves prediction history for later review
- supports a simple admin/director/doctor operating model

It is not a production medical system and does not provide validated treatment
recommendations or real-world clinical deployment guarantees.

## MVP Capabilities

### Auth and roles

- JWT login and protected API routes
- Public self-registration disabled
- Bootstrap first privileged user via CLI
- Admin can create directors and doctors
- Director can create doctors
- Doctor-level ownership for patient and prediction data

### Patient and prediction flow

- Canonical patient flow uses `/api/v1/model-patients`
- Canonical prediction flow uses `/api/v1/model-predictions`
- Prediction history and detail views are persisted in PostgreSQL
- Prediction details may include generated recommendation text when OpenAI is configured

### Admin and audit visibility

- Admin user listing and activation toggling
- Director doctor-management flow
- Recent audit-log visibility in the admin UI
- Dashboard analytics endpoints for doctor and director views

## Canonical Runtime Surface

### Frontend

- `/dashboard`
- `/model-patients`
- `/model-predictions`
- `/model-predictions/history`
- `/model-predictions/:id`
- `/admin`

### Backend

- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`
- `POST /api/v1/admin/directors`
- `POST /api/v1/admin/doctors`
- `GET /api/v1/admin/users`
- `GET /api/v1/model-schema`
- `POST /api/v1/model-patients`
- `POST /api/v1/model-predictions`
- `GET /api/v1/model-predictions`
- `GET /api/v1/model-predictions/{id}`

Legacy `/api/v1/patients` and `/api/v1/predictions` remain mounted for
compatibility only and are not the main MVP story.

## Architecture Summary

- Frontend: React + Vite single-page app
- Backend: FastAPI + SQLAlchemy + Alembic
- Database: PostgreSQL
- ML runtime: bundled pickle artifact plus JSON schema metadata in `ml/`
- Deployment path: local Docker Compose or hybrid local backend + Docker Postgres

See [Architecture](ARCHITECTURE.md) for module boundaries and data flow.

## Data and Model Assumptions

- Runtime inference uses bundled artifacts already present in `ml/`
- The frontend schema is driven by `ml/yqralai_model_info.json`
- Missing required features are defaulted to `0.0` during inference and exposed
  in API responses for transparency
- Response probabilities are for MVP/demo use only

## Honest Limitations

- No validated clinical deployment claims
- No production-grade token revocation
- Login rate limiting is in-memory only
- Frontend automated test coverage is minimal
- Recommendation generation depends on external OpenAI availability
- Toxicity/report ambitions from earlier planning documents are not the current
  canonical runtime path

## Definition of Demo-Ready

For the current MVP, the project is demo-ready when it can support this flow:

1. login with a provisioned user
2. create or open a model patient
3. run a model prediction
4. review saved history and prediction details
5. show admin or director management features if needed

That standard is different from being production-ready.
