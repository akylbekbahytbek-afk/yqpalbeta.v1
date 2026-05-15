# Demo and Defense Guide

## What To Demonstrate

The safest honest story for YqpalAI is:

1. provisioned clinical-style user workflow
2. structured patient entry driven by model schema
3. backend-served prediction with persisted history
4. role-aware administration and audit visibility

Avoid presenting the system as a production medical decision engine. Present it
as an MVP that demonstrates end-to-end integration of auth, data capture,
inference, persistence, and review workflows.

## Recommended Demo Accounts

- `admin`: to show system oversight, user provisioning, and audit visibility
- `director`: to show doctor management
- `doctor`: to show the core patient and prediction flow

Best live walkthrough usually starts with the doctor flow and uses admin/director
views afterward as short supporting evidence.

## Recommended Demo Flow

### Primary path

1. Log in as doctor
2. Open `Model Patients`
3. Create a model patient for `CRC`
4. Open `Model Predictions`
5. Select that patient and request one drug prediction
6. Show response probability and missing-feature transparency
7. Open prediction history
8. Open prediction details
9. If recommendation generation is configured, show stored recommendations

### Supporting path

1. Log in as admin
2. Open `Admin`
3. Show user list, active/inactive toggling, and recent audit activity
4. Optionally create a director or doctor account

### Optional director path

1. Log in as director
2. Open doctor-management flow
3. Show doctors owned by that director

## Best Demo Dataset

Smallest stable walkthrough dataset:

- one provisioned doctor account
- one model patient
- one saved prediction

If you want the walkthrough pre-seeded, use:

```powershell
cd backend
.\.venv\Scripts\python.exe scripts\seed_demo_ai_flow.py --email doctor@example.com --cancer-type CRC --drug FOLFOX
```

## Safest Demo Order

1. backend readiness check
2. login
3. model patient
4. prediction
5. prediction history/details
6. admin or director features

This order keeps the core value proposition visible before any role-management
branching.

## Likely Live Demo Failure Points

- Docker Postgres volume still bound to older credentials
- missing or mismatched local env values
- OpenAI recommendations unavailable because API key is not configured
- sparse patient input producing low-looking probabilities
- stale browser auth state if switching rapidly between accounts

## Backup Plan

If live creation fails, keep these fallbacks ready:

- a pre-seeded doctor account
- at least one pre-seeded model patient and prediction
- the prediction history page already populated
- screenshots or screen recording of the ideal happy path
- Swagger at `/docs` as a backend proof point if UI flow is unstable

## Honest Talking Points

Strongest points:

- full-stack integration from login to persisted prediction history
- role-aware access control across admin, director, and doctor flows
- schema-driven frontend form generation aligned to backend ML metadata
- predictions are stored and reviewable, not ephemeral notebook outputs
- clear MVP boundary and documented limitations

Weakest points to frame carefully:

- not production-ready or clinically validated
- no broad automated frontend test suite
- recommendation text depends on external OpenAI availability
- some legacy routes still coexist for compatibility
- the project is stronger on integration correctness than on large-scale deployment maturity

## Scope Framing For Defense

Use this wording:

- "This is an MVP clinical decision-support prototype."
- "The core contribution is end-to-end integration of structured patient input, role-aware workflows, and backend ML inference."
- "The project is demo-ready and reviewable, but not presented as a production medical system."

Avoid this wording:

- "ready for hospital deployment"
- "clinically validated treatment recommendation engine"
- "production security complete"
