-- Run as the runtime user after migrations and ETL.
BEGIN;
DO $$
BEGIN
  IF current_user <> 'credyrix_runtime'
    OR EXISTS (
      SELECT 1 FROM pg_roles WHERE rolname = current_user
      AND (rolsuper OR rolinherit OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls)
    )
    OR EXISTS (
      SELECT 1 FROM pg_auth_members WHERE member = current_user::regrole
    )
    OR has_database_privilege(current_database(), 'CREATE, TEMPORARY')
    OR EXISTS (
      SELECT 1 FROM pg_namespace WHERE has_schema_privilege(oid, 'CREATE')
    )
    OR has_schema_privilege('staging', 'USAGE')
  THEN
    RAISE EXCEPTION 'Unexpected runtime privileges';
  END IF;

  PERFORM count(*) FROM core.uci_clients;
  PERFORM count(*) FROM analytics.uci_month_observations;
  PERFORM manifest_sha256 FROM audit.etl_runs WHERE status = 'committed';
  BEGIN
    UPDATE core.uci_clients SET credit_limit_ntd = credit_limit_ntd WHERE false;
    RAISE EXCEPTION 'Runtime writes unexpectedly permitted';
  EXCEPTION WHEN insufficient_privilege THEN
    RAISE NOTICE 'Runtime SELECT works and UPDATE was denied';
  END;
END
$$;
ROLLBACK;
