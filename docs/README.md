# Documentation Index

This folder documents the current YqpalAI MVP as implemented in the repository.

Code is the source of truth. If a doc conflicts with `backend/`, `frontend/`, or `ml/`, treat the code as canonical.

## Active Docs

- [API](API.md)
  Current backend route surface, including canonical and legacy endpoints.

- [Architecture](ARCHITECTURE.md)
  Current frontend, backend, database, and ML runtime structure.

- [Security](SECURITY.md)
  Current authentication, authorization, request handling, and security limits.

- [Director Setup Guide](DIRECTOR_SETUP_GUIDE.md)
  Current bootstrap and account provisioning flow for admin, director, and doctor users.

- [Prediction Reports](REPORTS.md)
  Current status of the legacy HTML prediction report endpoint.

- [Analytics Endpoints](ANALYTICS_ENDPOINTS.md)
  Current doctor/director dashboard analytics endpoints and response shapes.

- [Demo and Defense Guide](DEMO_DEFENSE_GUIDE.md)
  Demo-facing walkthrough guidance. Useful for presentations, not a runtime spec.

## Current Canonical Runtime Flow

1. Log in with a provisioned account
2. Create or edit a model patient
3. Run a model prediction
4. Review prediction history and details
5. Optionally generate recommendations
6. Use admin or director features as needed

Canonical current route families:

- `/api/v1/model-patients`
- `/api/v1/model-predictions`

Legacy compatibility routes still exist, but they are not the main MVP flow:

- `/api/v1/patients`
- `/api/v1/predictions`
- `/api/v1/users`

## Archived / Historical Docs

These files were moved to `docs/archive/` because they reflect earlier planning or historical context more than the current runtime:

- `archive/LABELS.md`
- `archive/YqpalAI_MVP_SPEC_v1.0.md`

## Repo Entry Points

- Project overview and setup: [../README.md](../README.md)
- Backend entrypoint: `../backend/main.py`
- Frontend entrypoint: `../frontend/src/App.jsx`
