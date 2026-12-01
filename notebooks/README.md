# Notebooks

Run `uv sync --locked` and install the project kernel with
`uv run python -m ipykernel install --sys-prefix --name credyrix --display-name "Python (Credyrix)"`.

The public sequence is under `notebooks/uci_public_demo/`: acquisition,
quality, exploration, cleaning, and relational preparation. Run
`uv run python scripts/execute_public_notebooks.py` from the project root.
See the [UCI dataset card](../docs/UCI_DATASET_CARD.md) and
[attribution](../docs/DATA_LICENSES.md). Previous research notebooks are
retained locally under the suspended research profile.

Phase 2 uses `05_relational_data_analysis.ipynb`, `05a_sql_query_exploration.ipynb`
and `05b_etl_validation.ipynb`. Run the migration and two ETL loads first,
then run `uv run python scripts/execute_database_notebooks.py`. The notebooks
read the connection from the environment and show aggregate results.

Phase 3 uses the notebooks numbered 06, 06a, 06b and 07. Load the public
snapshot into a dedicated database with the Phase 3 migration, then run
`uv run python scripts/execute_business_notebooks.py`.
