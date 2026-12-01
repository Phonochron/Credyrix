# Credyrix: Lending Portfolio Intelligence System

Credyrix is an educational analytics and decision-support project for exploring lending portfolios and credit risk. It is not an automated lending approval system. Phase 0 establishes the development foundation; the Home Credit Default Risk dataset has not been acquired and no business findings or models are available.

## Setup (Windows)

Install Python 3.11 and [uv](https://docs.astral.sh/uv/), then run `uv sync --locked`. Start JupyterLab with `uv run jupyter lab` and select the project environment kernel configured in the notebook instructions. Run checks with `uv run ruff check .`, `uv run ruff format --check .`, and `uv run pytest -q`.

See [architecture](docs/ARCHITECTURE.md), [roadmap](docs/ROADMAP.md), and [notebooks](notebooks/README.md). Training is intended to run locally. Future deployment targets are Streamlit Community Cloud, Neon PostgreSQL, and Looker Studio; none is provisioned in Phase 0.
