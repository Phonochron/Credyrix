# ADR 0001: Technology stack

Status: accepted for Phase 0. Use Python 3.11, uv and a lockfile for reproducibility; JupyterLab for exploration; pytest and Ruff for validation. Use a src-layout package to separate reusable code from notebooks. Future targets are Streamlit Community Cloud, Neon PostgreSQL, and Looker Studio, with local training. These services are not provisioned. Railway and Render are excluded.
