# Notebooks

Run `uv sync --locked` and install the project kernel with
`uv run python -m ipykernel install --sys-prefix --name credyrix --display-name "Python (Credyrix)"`.

The public sequence is under `notebooks/uci_public_demo/`: acquisition,
quality, exploration, cleaning, and relational preparation. Run
`uv run python scripts/execute_public_notebooks.py` from the project root.
See the [UCI dataset card](../docs/UCI_DATASET_CARD.md) and
[attribution](../docs/DATA_LICENSES.md). Previous research notebooks are
retained locally under the suspended research profile.

Database and ETL uses `05_relational_data_analysis.ipynb`, `05a_sql_query_exploration.ipynb`
and `05b_etl_validation.ipynb`. Run the migration and two ETL loads first,
then run `uv run python scripts/execute_database_notebooks.py`. The notebooks
read the connection from the environment and show aggregate results.

Business analytics uses the notebooks numbered 06, 06a, 06b and 07. Load the public
snapshot into a dedicated database with the Business analytics migration, then run
`uv run python scripts/execute_business_notebooks.py`.

Credit risk modeling notebooks 08-12 read frozen artifacts produced by
`uv run python scripts/run_model_experiments.py` and
`uv run python scripts/evaluate_model.py`. With the Credyrix kernel installed
and the local database environment configured, execute them using
`uv run python scripts/execute_model_notebooks.py`. Running the notebooks
does not train or select a model. See the [model card](../docs/MODEL_CARD.md).

Notebook 13 validates the dashboard against the real approved PostgreSQL
snapshot and the verified frozen model. Configure the environment as described
in the [dashboard guide](../docs/DASHBOARD_GUIDE.md) and run
`uv run python -m scripts.execute_dashboard_notebook`.

Reporting and business intelligence reporting uses notebooks 14 and 15. Execute them with
`uv run python -m scripts.execute_reporting_notebooks` after installing the
Credyrix kernel for this environment.

Notebook 16 validates the real PostgreSQL, snapshot, workbook, BI and
frozen-model integration. Run
`uv run python -m scripts.execute_system_integration_notebook` after
configuring PostgreSQL and the trusted artifact root. See
[Testing guide](../docs/TESTING_GUIDE.md).

Notebook 17 checks snapshot and optional local/Neon PostgreSQL parity and
hosted health. Provide `CREDYRIX_LOCAL_DATABASE_URL`,
`CREDYRIX_NEON_RUNTIME_URL`, and `CREDYRIX_HOSTED_APP_URL` through secure
environment configuration as applicable. Run
`uv run python -m scripts.execute_cloud_deployment_notebook` with the
Credyrix kernel installed. Unconfigured cloud checks are reported as pending.
