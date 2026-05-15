# Analytics Endpoints

Current analytics endpoints power the doctor and director dashboard pages in the frontend.

Implemented routes:

- `GET /api/v1/analytics/director/dashboard`
- `GET /api/v1/analytics/doctor/dashboard`

Current frontend consumers:

- `frontend/src/pages/DirectorDashboard.jsx`
- `frontend/src/pages/DoctorDashboard.jsx`

## Important Current Scope Note

These analytics currently operate on the canonical model-flow entities:

- `model_patient_profile`
- `model_prediction`

They do not use the legacy `patient` + `prediction_requests` flow as their main data source.

## Director Analytics

### Route

```http
GET /api/v1/analytics/director/dashboard
Authorization: Bearer <director_token>
```

### Access

- requires business role `director`
- non-directors receive `403`

### Current response shape

```json
{
  "doctor_count": 2,
  "patient_count": 10,
  "prediction_count": 18,
  "cancer_type_distribution": {
    "CRC": 6,
    "Lung": 4
  },
  "doctors_summary": [
    {
      "doctor_id": 3,
      "doctor_name": "Doctor One",
      "email": "doctor1@example.com",
      "patient_count": 4,
      "prediction_count": 9,
      "created_at": "2026-03-01T10:00:00"
    }
  ],
  "predictions_by_doctor": [
    {
      "doctor_id": 3,
      "doctor_name": "Doctor One",
      "prediction_count": 9
    }
  ],
  "predictions_over_time": [
    {
      "date": "2026-03-01",
      "prediction_count": 3
    }
  ]
}
```

### Field meanings

- `doctor_count`: doctors linked to the current director
- `patient_count`: total canonical model patients owned by those doctors
- `prediction_count`: total canonical model predictions owned by those doctors
- `cancer_type_distribution`: grouped count by `model_patient_profile.cancer_type`
- `doctors_summary`: per-doctor summary rows
- `predictions_by_doctor`: per-doctor prediction counts, sorted descending
- `predictions_over_time`: daily counts for the last 30 days

## Doctor Analytics

### Route

```http
GET /api/v1/analytics/doctor/dashboard
Authorization: Bearer <doctor_token>
```

### Access

- requires business role `doctor`
- non-doctors receive `403`

### Current response shape

```json
{
  "patient_count": 4,
  "prediction_count": 9,
  "predictions_this_week": 3,
  "cancer_type_distribution": {
    "CRC": 2,
    "Lung": 2
  },
  "predictions_over_time": [
    {
      "date": "2026-03-01",
      "prediction_count": 1
    }
  ],
  "recent_predictions": [
    {
      "prediction_id": 10,
      "patient_name": "CRC #5",
      "therapy": "FOLFOX",
      "status": "done",
      "created_at": "2026-03-01T10:00:00",
      "response_prob": 0.73
    }
  ]
}
```

### Field meanings

- `patient_count`: canonical model patients owned by the current doctor
- `prediction_count`: canonical model predictions owned by the current doctor
- `predictions_this_week`: predictions from the last 7 days
- `cancer_type_distribution`: grouped count by cancer type
- `predictions_over_time`: daily counts for the last 30 days
- `recent_predictions`: latest predictions in a dashboard-friendly shape

Current note:

`recent_predictions.patient_name` is not a legacy human patient full name in the canonical flow. The current implementation formats it from model-patient data, typically as `<cancer_type> #<id>`.

## Current Implementation Notes

Implementation file:

- `backend/app/services/analytics_service.py`

Current behavior:

- aggregation is done in the backend service layer
- some counts use grouped aggregate queries
- some director summaries are assembled with multiple queries
- current code does not implement caching

## Current Frontend Usage

### Director dashboard

Current page expects:

- summary counts
- cancer type distribution
- doctor summaries
- predictions by doctor
- prediction timeline

### Doctor dashboard

Current page expects:

- summary counts
- cancer type distribution
- prediction timeline
- recent predictions list

## Error Behavior

Errors use the backend standard JSON error shape, for example:

```json
{
  "detail": "Only directors can access this endpoint",
  "error_code": "forbidden",
  "request_id": "..."
}
```

or

```json
{
  "detail": "Failed to retrieve director analytics",
  "error_code": "internal_error",
  "request_id": "..."
}
```

## Current Limitations

- analytics are role-scoped
- no date-range filtering is implemented
- no export endpoint is implemented
- no cache layer is implemented
- no real-time updates are implemented
