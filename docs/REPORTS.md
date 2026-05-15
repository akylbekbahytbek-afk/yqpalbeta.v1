# Prediction Reports

Current status: legacy compatibility feature

## Endpoint

```http
GET /api/v1/predictions/{prediction_id}/report
```

This endpoint belongs to the deprecated legacy prediction flow, not the canonical current MVP flow.

Canonical current prediction workflow uses:

- `/api/v1/model-predictions`
- `/api/v1/model-predictions/{id}`

## Auth and Access Rules

Current behavior:

- authentication required
- admin can access any legacy prediction report
- non-admin users can access only reports for predictions they requested

Implementation:

- `backend/app/services/predictions_service.py`

## Report Format

Current response format:

- HTML document
- `text/html; charset=utf-8`

Current sections in the generated HTML:

- header: `YqpalAI Prediction Report`
- prediction metadata
- patient summary
- probabilities
- feature snapshot
- disclaimers

## Current Included Fields

### Prediction metadata

- prediction ID
- requested timestamp
- requester
- therapy name

### Patient summary

- patient name if available
- gender
- external ID

### Probability block

- response probability
- calibrated response probability if present
- model version

### Feature snapshot

- key/value table built from stored `feature_snapshot_json`

### Disclaimer block

Current hardcoded message includes:

- `Public TCGA-based model; not clinical advice.`

## Failure Conditions

Current report generation returns an error when:

- prediction does not exist
- caller does not own the prediction and is not admin
- prediction status is not `done`
- prediction status is `failed`
- completed prediction is missing its stored result row

## Relationship to Current MVP

This report endpoint is implemented and usable, but it is not the main user flow.

Current canonical MVP review path is:

1. run prediction through `/api/v1/model-predictions`
2. review saved prediction history
3. open prediction details page

## Documentation Note

If user-facing documentation is written for the current MVP, this feature should be described as:

- implemented
- legacy
- not the main walkthrough
