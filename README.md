# Credyrix: Lending Portfolio Intelligence System

> **Educational credit portfolio analytics, model evidence, and lending simulations.**

[Live demo](https://credyrix-main.streamlit.app/) · [Dashboard](#interactive-dashboard) · [Data and attribution](docs/UCI_DATASET_CARD.md) · [Model card](docs/MODEL_CARD.md)

Credyrix brings historical UCI credit-card observations together with a separate synthetic lending example, interactive analysis, model evaluation, and reporting workflows.

**Scope:** Historical data and synthetic scenarios serve educational analysis. The model is not suitable for real lending decisions. See the deployment and testing reports below for the status of verification and remaining checks.

**Stack:** Python · Streamlit · PostgreSQL · pandas · scikit-learn

Reporting and business intelligence (v0.7.0) adds a Reporting Center, six report types, a 12-sheet
executive workbook, and BI-ready exports. Reporting and business intelligence is accepted as
**PASS WITH DEFERRED MANUAL BROWSER VERIFICATION**.

System integration (v0.8.0) validates integration and local deployment readiness and
is accepted with deferred manual browser verification. Hosted validation
and manual browser checks remain required in Cloud deployment before public
release. See [testing](docs/TESTING_GUIDE.md) and
[deployment readiness](docs/DEPLOYMENT_READINESS.md).

Cloud deployment (v0.9.0) builds on the verified private Streamlit and Neon staging baseline. See the
[deployment guide](docs/DEPLOYMENT_GUIDE.md) for setup and the
[cloud verification report](reports/development/cloud_deployment_completion.md)
for evidence and outstanding release checks.
See the [reporting guide](docs/REPORTING_GUIDE.md) and [optional BI setup](docs/BI_INTEGRATION.md).

Credyrix is an educational analytics and decision-support project for exploring consumer credit. Its public demo profile is based on UCI credit-card observations and a separate original synthetic lending example.

Install Python 3.11 and uv, then run `uv sync --locked`. Place the official UCI CSV in the path specified by the dataset card. From the project root:

```powershell
uv run python scripts/run_dataset_profile.py --profile uci_public_demo
uv run python -m ipykernel install --sys-prefix --name credyrix --display-name "Python (Credyrix)"
uv run python scripts/execute_public_notebooks.py
uv run pytest -q
```

See the [UCI dataset card](docs/UCI_DATASET_CARD.md), [license and attribution](docs/DATA_LICENSES.md), and [publication policy](docs/DATA_GOVERNANCE.md). Data engineering passes for the v0.2.0 public profile.

## Local PostgreSQL

Follow the [database and ETL setup](docs/ETL_PIPELINE.md) to migrate the database,
load the five public inputs, and run the SQL notebooks and integration tests.
See the [schema and ERD](docs/DATABASE_SCHEMA.md).

## Business and statistical analytics

The Business analytics runner generates audited aggregates and an executive report from
local PostgreSQL. Follow the [reproduction guide](docs/ANALYTICS_METHODOLOGY.md)
and [metric definitions](docs/BUSINESS_METRICS.md).

## Educational credit risk model

See the [model card](docs/MODEL_CARD.md), [protocol](docs/EXPERIMENT_PROTOCOL.md),
and [evaluation](docs/MODEL_EVALUATION.md) for local Credit risk modeling reproduction.
The fitted artifact estimates historical next-month default probability for
education. It is unsuitable for approval, rejection, or contemporary lending use.

## Interactive dashboard

Run `uv run python -m streamlit run dashboard/app.py` from the project root.
The default mode uses the verified aggregate snapshot. A local PostgreSQL
database and frozen artifact can be configured separately.
See the [dashboard guide](docs/DASHBOARD_GUIDE.md).
