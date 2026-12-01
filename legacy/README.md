# legacy/

**Archived reference code. Not part of the deployed Streamlit application.**

This folder holds the earlier React + Vite frontend and FastAPI +
PostgreSQL backend that this project evolved from. It is kept only so
the original design and implementation can be consulted.

- The Streamlit app (`../app.py`) does **not** import, call, or depend
  on anything in this folder.
- Do **not** run `pip install -r legacy/backend/requirements.txt` or
  `npm install` in `legacy/frontend/` as part of deploying or running
  the Streamlit app - neither is needed.
- It is safe to delete this entire folder without affecting the
  Streamlit application.
