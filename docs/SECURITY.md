# Security and data governance

- Keep database URLs in environment configuration. Use a separate
  migration role and a SELECT-only dashboard role. SQLAlchemy hides bound
  parameters, and dashboard provider errors use public-safe messages.
- Dashboard reads use read-only repeatable-read transactions. Portfolio
  limits are bound parameters and supported behavior clauses come from a
  fixed list. The test environment checks write denial.
- Snapshot and model evidence use pinned hashes. Model inference verifies
  reviewed artifact bytes before joblib deserialization and validates the
  expected feature and preprocessing metadata. Users cannot upload models.
- Reports use aggregate tables and source provenance. Numeric Excel cells
  remain numeric. Formula-like text is kept inert in XLSX and escaped in
  CSV. Generated files are ignored by Git.
- Home Credit remains suspended. Only the approved public dataset and
  independent synthetic aggregates are in publication scope. Do not bundle
  local model files, databases, secrets, or user-specific outputs.

The Phase 7 [completion report](../reports/development/phase_07_completion.md)
records tested controls, dependency scan scope, and remaining limitations.
