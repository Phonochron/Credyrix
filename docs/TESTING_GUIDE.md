# Testing guide

Run from the repository root with Python 3.11:

```powershell
uv lock --check
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run pytest -q -m "not integration"
```

For real PostgreSQL integration configure a loaded development database and
a separate, empty local database named `credyrix_phase02_test`. See
[ETL setup](ETL_PIPELINE.md). Use `CREDYRIX_DATABASE_URL` for the loaded
database and `CREDYRIX_TEST_DATABASE_URL` for the disposable one. Then run
`uv run pytest -q`. Do not count skipped integration cases as passing.
The CI workflow prepares both databases inside its temporary PostgreSQL
service and runs the same suite.

For the clean-kernel integration notebook, configure the loaded database
and trusted model root. Run:

```powershell
uv run python -m ipykernel install --sys-prefix --name credyrix --display-name "Python (Credyrix)"
uv run python -m scripts.execute_system_integration_notebook
```

## Manual browser check before public release

1. Start the app from the repository root using
   `uv run python -m streamlit run dashboard/app.py`. Open the local URL
   in Chrome or another supported browser.
2. At 1440 × 1000 and 390 × 844, open all nine pages from the sidebar.
   Check light and dark themes, chart and table rendering, horizontal
   overflow, mobile navigation and reduced-motion behavior.
3. In Reporting Center choose Executive and XLSX, generate it, then click
   Download report and Download checksum manifest. Open the downloaded
   workbook and verify 12 sheets and the 22.12% default rate. Compare the
   file hash to the manifest. Try a filtered Payments CSV ZIP or JSON
   report, and confirm that PostgreSQL-only filters are hidden in snapshot.
4. Check the documented error and empty states in the disposable
   environment. Record browser/version, viewport, theme, observed
   results, and screenshots of the desktop and mobile layouts. Include
   downloadable artifact names and the checksum outcome.
