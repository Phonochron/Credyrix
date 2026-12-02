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
Phase 6 adds aggregate Excel reporting and BI exports. The release version and
Phase 7 remain gated on recorded verification and external BI acceptance.
