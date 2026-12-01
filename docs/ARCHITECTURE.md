# Architecture

## Overview

```
Streamlit (app.py + pages/)
        |
        +-- auth/          session-based authentication, bcrypt hashing
        +-- services/       business logic + RBAC enforcement
        +-- database/       SQLAlchemy models, repository (queries), seed data
        +-- components/     reusable UI pieces (sidebar, charts, tables, cards)
        +-- utils/          formatting, validation, clinical reference ranges
        |
        v
   SQLAlchemy ORM
        |
        v
   SQLite (default, data/patient_dashboard.db)
   or PostgreSQL (if DATABASE_URL is configured)
```

## Why no FastAPI / JWT in this version

The original project (preserved under `legacy/`) was a React + Vite
frontend talking to a separate FastAPI backend over JWT-authenticated
HTTP requests. That separation exists to let an independent frontend
process talk to a backend process.

A native Streamlit app is a single, server-rendered Python process -
there is no separate client making HTTP requests to authenticate
against. Carrying JWT over here would add a signing-key/expiry surface
with no actual client to justify it. `st.session_state` is the correct,
idiomatic Streamlit session mechanism, and is what this app uses.

## Layering

- **`database/models.py`** - SQLAlchemy ORM models. Same entities as the
  original project (patients, vitals, medical records/diagnoses, lab
  results, users), reshaped slightly:
  - `LabResult` stores a numeric `result_value` and numeric
    `reference_low`/`reference_high` (not free-text strings), because
    the spec requires lab *status* to be computed from the value and
    range, not hardcoded - that's only possible with numeric fields.
  - `User.patient_id` links a `PATIENT`-role login to one specific
    patient record, enforcing real data isolation (a gap that existed,
    unaddressed, in the original FastAPI project).
- **`database/repository.py`** - every database query in the app lives
  here. Services call these functions; nothing else touches SQLAlchemy
  query syntax directly.
- **`services/`** - business logic, validation, and - critically -
  **role-based access enforcement**. `patient_service.list_visible_patients()`
  and `get_visible_patient()` make it structurally impossible for a
  `PATIENT`-role session to retrieve another patient's record, regardless
  of what any UI component does or doesn't render.
- **`components/`** - presentation only. No database queries, no
  business rules - they receive already-prepared data and render it.
- **`auth/`** - password hashing (bcrypt, called directly - see
  `auth/password.py` for why not `passlib`), login logic, and
  `st.session_state` helpers.

## Database selection

`database/connection.py`:

1. If a `.streamlit/secrets.toml` file exists and defines `DATABASE_URL`, use it.
2. Else if a `DATABASE_URL` environment variable is set, use it.
3. Else, use SQLite at `data/patient_dashboard.db`, creating the `data/`
   directory and the database file automatically.

Tables are created automatically via `Base.metadata.create_all()` on
first run - no manual migration step for the default SQLite path.

## Testing approach

`tests/` uses an in-memory SQLite database created directly in
`tests/conftest.py`, independent of the app's own `st.cache_resource`-
wrapped engine (which depends on a live Streamlit runtime context).
Each test gets a fresh, isolated in-memory database via `StaticPool`.

Script-level behavior (does the app actually boot, does login actually
work, does clicking a patient actually switch patients) is verified
separately using Streamlit's own `streamlit.testing.v1.AppTest`
framework, which runs `app.py` and the `pages/` scripts for real,
without needing a browser.
