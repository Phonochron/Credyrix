-- Run once as the migration owner, after ETL, on the dedicated database only.
BEGIN;
DO $$
BEGIN
  IF current_database() NOT IN ('neondb', 'credyrix', 'credyrix_phase08_verify') THEN
    RAISE EXCEPTION 'Use the dedicated Credyrix deployment database';
  END IF;
  EXECUTE format('REVOKE CREATE, TEMPORARY ON DATABASE %I FROM PUBLIC', current_database());
END
$$;

CREATE ROLE credyrix_runtime LOGIN NOINHERIT NOCREATEDB NOCREATEROLE;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA core, analytics, audit TO credyrix_runtime;
GRANT SELECT ON core.uci_clients, core.uci_outcomes, core.uci_monthly_history,
  core.synthetic_loans, core.synthetic_schedules, core.synthetic_payments,
  analytics.uci_client_history, analytics.uci_month_observations
  TO credyrix_runtime;
GRANT SELECT (status, ended_at, source_counts, loaded_counts, rejected_rows,
  duration_ms, profile, run_id, manifest_sha256) ON audit.etl_runs TO credyrix_runtime;
COMMIT;
