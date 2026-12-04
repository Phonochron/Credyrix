# Roadmap

1. Phase 0: environment, package, notebook, quality checks, and documentation.
2. Data acquisition and provenance, then quality audit and cleaning.
3. Exploration, relational and business analysis, and statistical analysis.
4. Feature engineering, baseline models, comparison, evaluation, and explainability.
5. Reporting and interactive visualization; deployment only after explicit approval.

Each phase requires verified outputs and documented limitations before proceeding. Dates, results, and later-phase implementations are not established.

Phase 1 passes for the public profile at v0.2.0. Phase 2 builds a local PostgreSQL foundation for UCI monthly history and original synthetic lending.

Phase 2 establishes local PostgreSQL migrations, ETL, validation and descriptive
SQL. Phase 3 analytics requires a separate review and authorization.

Phase 3 delivers exploratory portfolio, payment, synthetic lending and
statistical analysis. A later phase can review feature engineering with
train-only safeguards and separately authorized evaluation.

Phase 4 adds offline credit risk modeling and explainability for UCI. Any
Phase 5 interface or deployment work requires a separate decision.

Phase 5 implements and verifies the local dashboard. Hosted deployments,
Excel reporting and other Phase 6 scope require separate review.

Phase 6 (v0.7.0) adds aggregate Excel reporting, BI exports and a Reporting
Center. The portfolio release is accepted with deferred manual browser
verification after independent formula validation, regression checks and
the publication audit passed. Looker Studio report creation is optional
future work.

Phase 7 (v0.8.0) is accepted with deferred manual browser verification.
The local integration, deployment preparation and publication audit passed.
Phase 8 requires separate authorization.

Before public release, Phase 8 must verify hosted startup and Linux
runtime, remote GitHub Actions with PostgreSQL tests, desktop and mobile
layouts in both themes, actual report generation and downloads, frozen
model deployment and inference, hosted PostgreSQL and snapshot parity,
and secure deployment configuration.

Phase 8 preparation is tracked in the
[completion record](../reports/development/cloud_deployment_completion.md).
The v0.9.0 release requires verified hosted operation and an approved
release decision.
