# Deployment Guide

## Local deployment

```bash
python -m venv venv
source venv/bin/activate        # venv\Scripts\activate on Windows
pip install -r requirements.txt
streamlit run app.py
```

No database setup step is required - SQLite initializes and seeds
itself automatically on first run.

## Streamlit Community Cloud deployment

1. Push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in.
3. Click **New app**.
4. Select this GitHub repository and branch.
5. Set the main file path to:
   ```
   app.py
   ```
6. Click **Deploy**.

That's it - no Docker, no separate server, no Node.js, no manual
database setup. The app creates and seeds its own SQLite database on
first run, inside the Streamlit Cloud container's filesystem.

**Note on SQLite persistence on Streamlit Cloud:** the container
filesystem is not guaranteed to persist indefinitely across app
restarts/redeploys. For a demo/portfolio deployment this is fine (the
app reseeds itself automatically if the database is ever reset). For
anything you want to persist reliably across restarts, configure
PostgreSQL instead (see below).

## Python version compatibility

- The app was developed and tested (pytest + Streamlit `AppTest`) on
  **Python 3.12**.
- Every pinned dependency, **including the full transitive tree
  (47 packages)**, was verified to resolve to prebuilt wheels on
  Python 3.11, 3.12, and 3.13 - so no package needs to compile from
  source on Streamlit Community Cloud regardless of which of those
  versions you select. (This check caught `psycopg2-binary==2.9.9`,
  which lacks Python 3.13 wheels, so it is pinned to `2.9.10`.)
- The app code itself has only been *run* on 3.12. If you choose
  3.11 or 3.13 on Streamlit Cloud and see a problem, please check the
  app logs first.

## Secrets configuration

This app requires **no secrets by default** - it works entirely with
the auto-created SQLite database.

If you want to use PostgreSQL instead:

**Locally:** copy `.streamlit/secrets.toml.example` to
`.streamlit/secrets.toml` (gitignored) and set `DATABASE_URL`.

**On Streamlit Community Cloud:** open your app's settings → **Secrets**,
and paste:

```toml
DATABASE_URL = "postgresql+psycopg2://user:password@host:5432/dbname"
```

## SQLite behavior

- Default database: `data/patient_dashboard.db`.
- Created automatically if it doesn't exist.
- Seeded automatically with synthetic demo data if empty.
- Safe to delete the file to reset the app to a fresh seeded state.

## Optional PostgreSQL configuration

Set `DATABASE_URL` (via secrets or an environment variable) to any
valid SQLAlchemy PostgreSQL connection string, e.g.:

```
postgresql+psycopg2://user:password@host:5432/dbname
```

When set, the app uses PostgreSQL instead of SQLite - no code changes
needed either way.

## Troubleshooting

**`ModuleNotFoundError`**
Run `pip install -r requirements.txt` again inside the same virtual
environment you're using to run `streamlit run app.py`.

**Database initialization failure**
Check the error message shown in the app (it will not show a raw
traceback) and the server logs for the real underlying error. If using
PostgreSQL, confirm `DATABASE_URL` is correct and the database is
reachable from wherever the app is running.

**Missing secrets**
Not an error for the default SQLite setup - secrets are entirely
optional. If you intended to use PostgreSQL and the app is still using
SQLite, double check `DATABASE_URL` is actually set in secrets or the
environment the app process sees.

**Streamlit Cloud startup failure**
Check the app's logs in the Streamlit Cloud dashboard. Most commonly
this is a missing dependency (confirm `requirements.txt` is at the
repository root) or an incorrect main file path (must be `app.py`).

**Permission issues (local)**
Ensure the process running `streamlit run app.py` has write access to
the `data/` directory, since SQLite needs to create a file there.
