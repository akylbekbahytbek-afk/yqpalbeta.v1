# YqpalAI API

Current backend entrypoint: `backend/main.py`

Base API prefix for application routes: `/api/v1`

Important:

- Code is the source of truth.
- The current canonical MVP flow uses `model-patients` and `model-predictions`.
- Legacy `patients` and `predictions` routes remain mounted for compatibility and are deprecated.

## Non-Versioned Routes

### `GET /`

Returns a simple welcome payload and `/docs` link.

### `GET /health/live`

Liveness endpoint.

### `GET /health/ready`

Readiness endpoint. Current checks:

- database connection
- model artifact availability and schema/bundle consistency

### `GET /health`

Alias for readiness.

## Authentication

### `POST /api/v1/auth/register`

Public registration is disabled.

Current behavior: always returns `403 Forbidden`.

### `POST /api/v1/auth/login`

Authenticate with email and password.

Request:

```json
{
  "email": "doctor@example.com",
  "password": "your-password"
}
```

Response:

```json
{
  "access_token": "<jwt>",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "doctor@example.com",
    "username": "doctor",
    "full_name": "Doctor Example",
    "is_active": true,
    "role": "doctor",
    "director_id": null,
    "roles": [
      { "id": 1, "name": "user" }
    ],
    "created_at": "2026-03-01T10:00:00"
  }
}
```

Notes:

- Login rate limiting is in-memory and per process only.
- Failed login errors use structured JSON with `error_code` and `request_id`.

### `GET /api/v1/auth/me`

Return the current authenticated user.

Auth: Bearer token required.

### `POST /api/v1/auth/logout`

Client-side logout acknowledgement.

Auth: Bearer token required.

## Role Model

There are two layers of access control in the current implementation.

- Business role in `user.role`: `doctor` or `director`
- System roles in `user_roles`: includes `admin`

Important:

- `admin` is not a `user.role` enum value
- docs and UI should treat admin as a separate system role layered on top of a user

## Admin Routes

### `GET /api/v1/admin/test`

Simple admin-only access check.

### `POST /api/v1/admin/directors`

Create a director account.

Auth: admin required.

### `POST /api/v1/admin/doctors`

Create a doctor account.

Auth: admin required.

### `GET /api/v1/admin/users`

List users.

Auth: admin required.

Query params:

- `role`: `doctor`, `director`, or `admin`
- `is_active`: `true` or `false`

### `PATCH /api/v1/admin/users/{user_id}/active`

Activate or deactivate a user.

Auth: admin required.

Request:

```json
{
  "is_active": false
}
```

## Director Routes

### `POST /api/v1/directors/doctors`

Create a doctor account linked to the current director.

Auth: director required.

### `GET /api/v1/directors/doctors`

List doctors linked to the current director.

Auth: director required.

## Audit Routes

### `GET /api/v1/audit`

List audit log entries.

Auth: admin required.

Query params:

- `limit` default `50`, max `200`
- `offset`
- `action`
- `user_id`

## Analytics Routes

### `GET /api/v1/analytics/director/dashboard`

Director dashboard analytics.

Auth: director required.

Current response includes:

- `doctor_count`
- `patient_count`
- `prediction_count`
- `cancer_type_distribution`
- `doctors_summary`
- `predictions_by_doctor`
- `predictions_over_time`

Important:

These analytics currently use canonical model-flow entities (`model_patient_profile`, `model_prediction`).

### `GET /api/v1/analytics/doctor/dashboard`

Doctor dashboard analytics.

Auth: doctor required.

Current response includes:

- `patient_count`
- `prediction_count`
- `predictions_this_week`
- `cancer_type_distribution`
- `predictions_over_time`
- `recent_predictions`

## Therapy Routes

These routes are still implemented, but they are not the canonical MVP flow.

### `GET /api/v1/therapies/`

List therapies.

Auth: any authenticated user.

### `POST /api/v1/therapies/`

Create therapy.

Auth: admin required.

### `GET /api/v1/therapies/{therapy_id}`

Get therapy by ID.

Auth: any authenticated user.

### `PATCH /api/v1/therapies/{therapy_id}`

Update therapy.

Auth: admin required.

### `DELETE /api/v1/therapies/{therapy_id}`

Delete therapy.

Auth: admin required.

## Model Schema Routes

Current source of truth: `ml/yqralai_model_info.json`

### `GET /api/v1/model-schema`

Return the full model schema summary.

### `GET /api/v1/model-schema/cancer-types`

Return available cancer types.

### `GET /api/v1/model-schema/{cancer_type}`

Return schema details for one cancer type.

Current note:

These schema routes are public in the current code.

## Canonical Model Patient Routes

### `POST /api/v1/model-patients`

Create a model patient.

Auth: authenticated user required.

Request example:

```json
{
  "cancer_type": "CRC",
  "clinical": {
    "age_years": 60,
    "gender_male": 1,
    "stage_ord": 3
  },
  "immune": {
    "CD8 T cells - quanTIseq_lsei_TIL10": 0.22
  },
  "genes": {
    "SLC10A1": 1
  },
  "msi": {}
}
```

Validation rules:

- `clinical` must include the required `clinical_features` for the chosen cancer type
- unknown `clinical`, `immune`, `genes`, or `msi` keys are rejected
- payload extra fields are forbidden

### `GET /api/v1/model-patients`

List model patients visible to the current user.

Current behavior:

- owner-scoped for normal users
- admin can see all

### `GET /api/v1/model-patients/{model_patient_id}`

Get one model patient.

### `PATCH /api/v1/model-patients/{model_patient_id}`

Update one model patient.

### `DELETE /api/v1/model-patients/{model_patient_id}`

Delete one model patient.

## Canonical Model Prediction Routes

### `POST /api/v1/model-predictions`

Run a prediction for a model patient.

Auth: authenticated user required.

Request:

```json
{
  "model_patient_id": 123,
  "drugs": ["FOLFOX"]
}
```

Response shape:

```json
{
  "id": 1,
  "model_patient_id": 123,
  "cancer_type": "CRC",
  "model_version": "yqralai_v1.0",
  "requested_drugs": ["FOLFOX"],
  "per_drug": [
    {
      "drug": "FOLFOX",
      "response_probability": 0.41,
      "missing_required_features": [
        "some_feature"
      ]
    }
  ],
  "created_at": "2026-03-01T10:00:00"
}
```

Current behavior:

- if `drugs` is omitted, backend uses all available drugs for the selected cancer type
- unsupported drugs are rejected
- missing required features are defaulted to `0.0` during inference and returned in `missing_required_features`

### `GET /api/v1/model-predictions`

List model predictions.

Query params:

- `model_patient_id` optional

### `GET /api/v1/model-predictions/{prediction_id}`

Get one model prediction.

### `GET /api/v1/model-predictions/{prediction_id}/recommendations`

Get saved recommendations for a prediction.

Current behavior:

- returns `404` if recommendations do not exist yet
- ownership is checked in service code
- admin bypass is not implemented here in current code

### `POST /api/v1/model-predictions/{prediction_id}/recommendations`

Generate and save recommendations.

Current behavior:

- uses OpenAI if configured
- falls back to deterministic local supportive guidance if provider call fails
- stores the resulting JSON in the database
- recommendation generation is synchronous

## Deprecated Compatibility Routes

### Users

- `GET /api/v1/users`

Deprecated admin user list. Current canonical admin list route is `/api/v1/admin/users`.

### Patients

- `POST /api/v1/patients`
- `GET /api/v1/patients`
- `GET /api/v1/patients/{patient_id}`
- `PATCH /api/v1/patients/{patient_id}`
- `DELETE /api/v1/patients/{patient_id}`
- `PATCH /api/v1/patients/{patient_id}/clinical-profile`
- `POST /api/v1/patients/{patient_id}/labs`
- `GET /api/v1/patients/{patient_id}/labs`
- `POST /api/v1/patients/{patient_id}/markers`
- `GET /api/v1/patients/{patient_id}/markers`

### Predictions

- `POST /api/v1/predictions`
- `GET /api/v1/predictions`
- `GET /api/v1/predictions/{prediction_id}`
- `GET /api/v1/predictions/{prediction_id}/report`

These routes remain mounted, but they are legacy and should not be presented as the main MVP flow.
