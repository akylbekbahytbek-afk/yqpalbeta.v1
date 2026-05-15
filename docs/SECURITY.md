# Security Notes

This document reflects the current implementation in the repository. It does not claim production-grade hardening.

## Authentication

Current auth model:

- bearer JWT tokens
- login with email and password
- token expiry enforced
- authenticated routes use DB-current-user state, not only token claims

Relevant code:

- `backend/app/core/security.py`
- `backend/app/api/v1/auth.py`

### Implemented

- JWT validation on protected endpoints
- expiry (`exp`) in tokens
- invalid or expired tokens return `401`
- disabled users are rejected even if the token is otherwise valid
- current roles are reloaded from the database

### Not implemented

- refresh tokens
- token revocation or server-side session invalidation
- password reset flow
- MFA

## Authorization

Current authorization model combines:

- business role checks: doctor vs director
- system role checks: admin
- owner-based resource checks

Examples:

- admin-only: `/api/v1/admin/*`, `/api/v1/audit`
- director-only: `/api/v1/directors/*`, `/api/v1/analytics/director/dashboard`
- doctor-only: `/api/v1/analytics/doctor/dashboard`
- owner/admin model-patient and model-prediction access in canonical services

Important current caveat:

- recommendation endpoints enforce owner checks in service code and do not currently implement admin bypass

## Password Handling

Current password policy:

- minimum length: 8
- common weak passwords are rejected from a small denylist

Current password hashing:

- Passlib context with `argon2`, `bcrypt`, and `pbkdf2_sha256`

This is implemented in:

- `backend/app/core/security.py`

## Public Registration

Current behavior:

- `POST /api/v1/auth/register` exists
- public self-registration is disabled
- route returns `403`

This should be documented as an intentional product restriction.

## Login Rate Limiting

Current implementation:

- in-memory per-IP limiter on `POST /api/v1/auth/login`
- limit: 10 failed attempts per 5 minutes
- returns `429` with `Retry-After`

Important limitation:

- this is per process only
- it is not sufficient for multi-instance or edge-distributed production deployments

## Request Tracing and Error Handling

Current backend behavior:

- each request gets a request ID
- response includes `X-Request-ID`
- error JSON includes `request_id`
- standardized error JSON includes `detail` and `error_code`

Implemented in:

- `backend/app/core/errors.py`

## CORS

Current CORS behavior:

- enabled only when `CORS_ORIGINS` is configured
- supports credentials
- wildcard `*` is not used with credentials

Default local compose values allow localhost frontend origins.

## Secrets and Configuration

Current sensitive values include:

- database credentials
- JWT secret
- OpenAI API key
- bootstrap admin password

Confirmed env templates and config sources:

- `backend/app/core/config.py`
- `docker-compose.yml`
- `compose.env.example`

Important current repository note:

- the repo-root `.env` currently contains real-looking secrets and should not be treated as a safe committed example
- any real secrets in version control should be rotated and removed from tracked files

## Recommendation Generation Security Notes

Current recommendation generation:

- uses external OpenAI API if configured
- otherwise may fall back to deterministic local text
- is synchronous in the request path
- stores returned recommendation JSON in the database

Current recommendation prompts explicitly frame output as supportive guidance, not medical advice.

This is not a substitute for clinical review.

## Current Security Limitations

- not production-ready security posture
- no refresh token flow
- no centralized rate limiter
- no reverse proxy or edge hardening shown in repo
- no audit retention or rotation policy documented in code
- frontend stores bearer token in `localStorage`
- model schema endpoints are public in current code
