# Patient Dashboard — Streamlit Healthcare Analytics Platform

## Overview

A genuine, native Streamlit healthcare dashboard: patient search and
selection, vitals, a blood pressure chart, diagnosis history, lab
results, role-based patient management, and an analytics page - all
backed by a real SQLAlchemy database (SQLite by default, optional
PostgreSQL).

**This application uses synthetic, computer-generated demonstration
data only and is not intended for real clinical use.**

It evolved from an earlier React + Vite / FastAPI implementation
(preserved under `legacy/` for reference) into this self-contained
Streamlit application, so it can deploy directly to Streamlit Community
Cloud with zero separate backend, zero Node.js, and zero manual
database setup.

## Features

- Email/password login with bcrypt-hashed passwords and real session management
- Role-based access control: `ADMIN`, `DOCTOR`, `PATIENT`, enforced in the service layer (not just hidden in the UI)
- `PATIENT`-role accounts can only ever see their own record - structurally, not just by convention
- Real, functional patient search (name, last name, or patient ID) and real patient switching
- Patient profile, vital-sign cards, a Plotly blood pressure chart, expandable diagnosis history, and a filterable lab results table with status computed from stored values and reference ranges (not hardcoded labels)
- Patient CRUD for ADMIN users: create, edit, archive (soft-delete), and reactivate
- An Analytics page computing real aggregate statistics from the database (active patient count, age/gender distribution, elevated-BP count, common diagnoses)
- Graceful empty states (a patient with no vitals/labs/diagnoses yet) and user-friendly error messages (no raw tracebacks shown to users)
- Automatic database initialization and synthetic data seeding on first run

## Architecture

```
Streamlit
SQLite (default) or PostgreSQL (optional, via DATABASE_URL)
SQLAlchemy ORM
Plotly (charts)
Session-based authentication (st.session_state), bcrypt password hashing
services/ for business logic + RBAC, components/ for presentation only
```

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the full breakdown,
including why this version deliberately does not use JWT (that's a
separate-client concern; this is a single server-rendered process).

## Roles and Permissions

Enforced in the service layer and on each page (not merely hidden in the UI):

| Capability | ADMIN | DOCTOR | PATIENT |
|---|:-:|:-:|:-:|
| View / search patients | ✅ | ✅ | Own record only |
| View patient profile, vitals, diagnoses, lab results | ✅ | ✅ | Own record only |
| Create / edit / archive / reactivate patients | ✅ | ❌ | ❌ |
| View Analytics page | ✅ | ❌ | ❌ |

A `PATIENT` account is linked to exactly one patient record. Forcing
the selected-patient value in session state to another patient's ID
does not expose that record - verified by test (the app falls back to
the user's own record).

## Screenshots

*(Add screenshots here after your first local run - e.g.
`docs/screenshots/login.png`, `dashboard.png`, `analytics.png`.)*

## Local Setup

Create and activate a virtual environment:

```bash
python -m venv venv
```

macOS / Linux:

```bash
source venv/bin/activate
```

Windows (PowerShell):

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies and run:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open the URL Streamlit prints (typically `http://localhost:8501`). On
first run the app automatically creates a local SQLite database
(`data/patient_dashboard.db`), creates all tables, and seeds synthetic
demo data - there is no migration step and no manual database setup.

**Seed data** (deterministic, verified on a fresh database): 18
patients, 108 vital-sign readings, 32 diagnosis records, 66 lab
results, and 3 user accounts.

## Demo Login

| Role | Email | Password |
|---|---|---|
| Doctor | `demo@patientdashboard.app` | `DemoPassword123!` |
| Admin | `admin@patientdashboard.app` | `DemoPassword123!` |
| Patient | `patient@patientdashboard.app` | `DemoPassword123!` |

These are local demo accounts seeded with synthetic data only - not
real user accounts.

## Testing

`pytest` is a development dependency, so it lives in
`requirements-dev.txt` rather than `requirements.txt` (Streamlit Cloud
doesn't need it):

```bash
pip install -r requirements-dev.txt
python -m pytest
```

The suite has 41 tests covering authentication, RBAC/patient isolation,
patient CRUD and search, vitals, lab status computation, diagnoses, and
analytics - all run against an isolated in-memory database, never the
app's real data.

In addition to the automated suite, the app's actual Streamlit scripts
were exercised using Streamlit's own `AppTest` framework (which runs
`app.py` and the `pages/` scripts for real, without a browser): login
for all three roles, invalid login, patient switching (A→B→C→A),
session-state tampering by a `PATIENT` user, create/edit/archive/
reactivate patient flows with database persistence checks, empty
states for a patient with no data, search with results/no results,
and duplicate-patient rejection. `AppTest` is not pixel-level visual
verification - give the deployed app a quick look in a browser.

## Streamlit Cloud Deployment

```
GitHub repository
   ↓
Streamlit Community Cloud (share.streamlit.io)
   ↓
New app
   ↓
Select repository
   ↓
Select branch
   ↓
Main file path: app.py
   ↓
Deploy
```

1. Push this repository to GitHub.
2. Open [Streamlit Community Cloud](https://share.streamlit.io) and sign in.
3. Click **New app**.
4. Select this repository.
5. Select the branch.
6. Set the main file path to `app.py`.
7. Click **Deploy**.

> **PostgreSQL is not required for the standard Streamlit Cloud
> deployment.** No secrets, Docker, Node.js, FastAPI server, or manual
> database setup are needed either - the app creates and seeds its own
> SQLite database on first run. Full details, including optional
> PostgreSQL configuration, in [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md).

## Environment / Secrets

No secrets are required by default. To use PostgreSQL instead of the
built-in SQLite database, set `DATABASE_URL` via `.streamlit/secrets.toml`
(local, gitignored - copy from `.streamlit/secrets.toml.example`) or via
your Streamlit Cloud app's **Secrets** settings. See
[`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) for exact steps.

## Data Disclaimer

All patient, vitals, diagnosis, and lab data in this application is
**synthetic**, generated via the `Faker` library with a fixed random
seed. No real patient information is stored or processed anywhere in
this system.

## Security Disclaimer

This is a portfolio/demonstration project, not a certified medical or
production system. Specifically, it is **not**:

- HIPAA or GDPR compliant
- Validated or intended for real clinical use or medical decision-making
- Backed by any production-grade security review or certification

It does implement real, non-trivial security practices appropriate to
its scope: bcrypt password hashing (never plaintext), parameterized
queries via SQLAlchemy (no raw SQL string interpolation), backend-enforced
authorization (not just hidden UI), and no secrets committed to source
control.

## Known Limitations

- SQLite on Streamlit Community Cloud is not guaranteed to persist
  indefinitely across container restarts - fine for a demo (it
  reseeds itself), not for data you need to keep long-term; use
  PostgreSQL for that.
- No rate limiting or account lockout on login.
- Lab "Critical" status uses a simple, documented 50%-outside-range
  heuristic (see `utils/clinical_ranges.py`) - illustrative, not a
  clinical standard.
- No file uploads, appointment scheduling, or AI/ML features -
  intentionally out of scope for this phase.

## Future Improvements

- PostgreSQL connection pooling tuned for a real multi-user deployment
- Audit logging of who viewed/edited which patient record
- Patient self-registration flow for the `PATIENT` role
- Exportable PDF/CSV patient summaries
