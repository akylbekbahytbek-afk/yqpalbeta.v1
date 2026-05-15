# Director Setup Guide

This guide reflects the current account bootstrap and provisioning flow implemented in code.

Important:

- public self-registration is disabled
- the first privileged account is created by CLI
- `admin` is a system role, not a `user.role` value

## Current Provisioning Model

Current intended chain:

1. create the first privileged user with the CLI
2. that user receives the `admin` system role
3. admin creates director accounts
4. admin or director creates doctor accounts
5. doctor uses the main prediction workflow

## Step 1: Apply Migrations

```powershell
cd backend
.\.venv\Scripts\python.exe -m alembic -c alembic.ini upgrade head
```

## Step 2: Ensure Reference Roles Exist

You can bootstrap reference roles explicitly:

```powershell
cd backend
.\.venv\Scripts\python.exe scripts\bootstrap_reference_data.py
```

This creates default system roles such as:

- `user`
- `admin`

## Step 3: Create the First Privileged User

Use the CLI bootstrap script:

```powershell
cd backend
.\.venv\Scripts\python.exe scripts\create_admin.py --email admin@example.com --username admin --password <local-password> --full-name "Admin Example" --user-role director
```

Important:

- allowed `--user-role` values are currently `doctor` or `director`
- the script then assigns the `admin` system role separately
- `--user-role admin` is not valid in the current code

Use `director` if you want the first privileged user to also be a director in business-role terms.

## Step 4: Log In as Admin and Create a Director

API route:

- `POST /api/v1/admin/directors`

Example request:

```json
{
  "email": "director@example.com",
  "username": "director",
  "password": "<local-password>",
  "full_name": "Director Example"
}
```

Current result:

- creates a user with `role = "director"`

## Step 5: Create Doctors

### Option A: admin creates doctor

API route:

- `POST /api/v1/admin/doctors`

Example:

```json
{
  "email": "doctor@example.com",
  "username": "doctor",
  "password": "<local-password>",
  "full_name": "Doctor Example",
  "director_id": 2
}
```

### Option B: director creates doctor

API route:

- `POST /api/v1/directors/doctors`

Example:

```json
{
  "email": "doctor2@example.com",
  "username": "doctor2",
  "password": "<local-password>",
  "full_name": "Doctor Two"
}
```

Current result:

- doctor is created with `director_id` set to the current director

## Listing Doctors

### For directors

Route:

- `GET /api/v1/directors/doctors`

Returns only doctors linked to the current director.

### For admins

Route:

- `GET /api/v1/admin/users`

Can be filtered with:

- `role=doctor`
- `role=director`
- `role=admin`
- `is_active=true|false`

## Current Frontend Pages Related to This Flow

- `/admin`
- `/doctors-management`

Current behavior:

- `/admin` is admin-only
- `/doctors-management` is director-only

## Troubleshooting

### `403` when creating a director

Check:

- caller has admin system role
- request is sent to `/api/v1/admin/directors`

### `403` when director creates doctor

Check:

- caller business role is `director`
- caller token was issued after the user existed with that role

### Login works but access is denied after disabling a user

Current auth re-checks DB state on protected requests. Disabled users should be rejected after their next protected request.

## Current Code References

- bootstrap script: `backend/scripts/create_admin.py`
- admin routes: `backend/app/api/v1/admin.py`
- director routes: `backend/app/api/v1/directors.py`
- auth and role checks: `backend/app/core/security.py`
