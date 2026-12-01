# Architecture

Future flow: source data ? ingestion and validation ? transformations and relational storage ? analytics and features ? local model training and evaluation ? reports and visualization. The `src/credyrix` package will house modular implementations as phases require them; notebooks orchestrate reproducible analysis. Configuration, SQL, tests, data, reports, and artifacts have separate directories.

Phase 0 contains no pipeline, database, trained model, dashboard, or cloud resources. Raw and processed data and generated artifacts remain local; code, documentation, locks, and approved small fixtures may be tracked.
