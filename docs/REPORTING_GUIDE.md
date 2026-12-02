# Phase 6 reporting guide

Reports reuse the verified Streamlit providers. The workbook includes approved
aggregates, scope, provenance, definitions, and limitations. Phase 6 was
accepted at v0.7.0 with manual browser verification deferred to Phase 7.

```powershell
uv sync --locked
uv run python -m scripts.generate_reports --source snapshot --report executive --format xlsx
uv run python -m scripts.generate_reports --report payments --months 2005-05-01 2005-06-01 --format csv
uv run python -m scripts.generate_reports --source postgresql --report portfolio --credit-limit 10000 100000 --format json
uv run python -m scripts.export_bi_data --source snapshot
```

Report IDs are `executive`, `portfolio`, `payments`, `synthetic`, `model`, and
`governance`. Reporting Center previews the selected scope and provides the
artifact and SHA-256 manifest. Configure PostgreSQL as in [ETL Pipeline](ETL_PIPELINE.md).
The source is explicit and connection failures leave it unchanged. Both modes
support payment month ranges. PostgreSQL also supports portfolio credit limits
in NTD and the synthetic loan status scope. Filters are only applied to their
own report type. The model report uses the frozen historical internal holdout.

Each run creates a fresh folder under `reports/generated` or the supplied
`--output-dir`. The manifest records UTC generation time and checksums
separately from analytical data. XLSX package bytes can differ between runs.
CSV tables use UTF-8 and empty fields for nulls. JSON retains nulls.

The executive workbook contains 12 sheets. Python-computed aggregates are
authoritative. The Executive Summary check independently divides observed
defaults by labeled clients in Excel, with a blank result for zero labels.
OpenPyXL reload validates the formula text and references and Python verifies
the expected result. This independent check satisfies the revised release
criteria. Native Excel recalculation is unverified for this release. Snapshot
statistics reproduce only the H4 contrast disclosed in the pinned snapshot.
PostgreSQL computes all four predeclared contrasts through the existing
analytics engine.
