# Notebooks

Run `uv sync --locked` and install the project kernel with
`uv run python -m ipykernel install --sys-prefix --name credyrix --display-name "Python (Credyrix)"`.

The public sequence is under `notebooks/uci_public_demo/`: acquisition,
quality, exploration, cleaning, and relational preparation. Run
`uv run python scripts/execute_public_notebooks.py` from the project root.
See the [UCI dataset card](../docs/UCI_DATASET_CARD.md) and
[attribution](../docs/DATA_LICENSES.md). Previous research notebooks are
retained locally under the suspended research profile.
