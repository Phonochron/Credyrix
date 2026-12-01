"""Validate and transactionally load the approved public snapshot."""

import json
from datetime import UTC, datetime
from time import perf_counter
from uuid import uuid4

import pandas as pd
import psycopg
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from credyrix.config import PROJECT_ROOT
from credyrix.ingestion.profiles import select_profile
from credyrix.ingestion.source import inventory
from credyrix.ingestion.uci import load, monthly_history
from credyrix.transformation.synthetic import generate

PROFILE = "uci_public_demo"
TABLES = (
    "uci_clients",
    "uci_monthly_history",
    "synthetic_loans",
    "synthetic_schedules",
    "synthetic_payments",
)
CORE = ("uci_clients", "uci_outcomes", *TABLES[1:])
LABEL = "default_payment_next_month"


def require_public_profile(profile):
    if profile != PROFILE:
        raise ValueError("ETL accepts only uci_public_demo")


def snapshot(root=PROJECT_ROOT):
    profile = select_profile(PROFILE, root)
    directory = root / profile["output"]
    policy = json.loads((root / "configs/publication_allowlist.json").read_text())
    manifest_path = directory / "manifest.json"
    manifest_id = inventory(manifest_path)["sha256"]
    if (
        manifest_id
        != policy["artifact_sha256"][manifest_path.relative_to(root).as_posix()]
    ):
        raise ValueError("Public manifest checksum mismatch")
    manifest = json.loads(manifest_path.read_text())
    if manifest["profile"] != PROFILE or tuple(manifest["tables"]) != TABLES:
        raise ValueError("Public manifest profile or table set mismatch")
    if manifest["source"] != inventory(root / profile["input"]):
        raise ValueError("Public raw source checksum mismatch")
    clients = load(root, profile)
    expected_frames = (
        clients,
        monthly_history(clients),
        *generate(profile["synthetic_seed"]),
    )
    frames = {}
    checksums = {"source": manifest["source"]["sha256"]}
    for name, expected in zip(TABLES, expected_frames, strict=True):
        path = directory / f"{name}.csv"
        entry = manifest["tables"][name]
        actual = inventory(path)
        origin = PROFILE if name.startswith("uci_") else "original_synthetic"
        if actual["sha256"] != policy["artifact_sha256"][
            path.relative_to(root).as_posix()
        ] or entry != {**actual, "rows": len(expected), "origin": origin}:
            raise ValueError(f"Manifest or checksum mismatch for {name}")
        frame = pd.read_csv(path)
        for col in ("originated", "due", "paid_on"):
            if col in expected:
                expected = expected.assign(**{col: expected[col].astype("str")})
        try:
            pd.testing.assert_frame_equal(frame, expected)
        except AssertionError:
            raise ValueError(f"Schema or validated values differ for {name}") from None
        frames[name] = frame
        checksums[name] = actual["sha256"]
    return manifest_id, frames, checksums


def _stage(conn, frames):
    with conn.connection.driver_connection.cursor() as cursor:
        for name, frame in frames.items():
            conn.exec_driver_sql(f"DELETE FROM staging.{name}")
            if name == "uci_clients":
                frame = frame[[col for col in frame.columns[:6]] + [LABEL]]
            elif name == "uci_monthly_history":
                frame = frame[
                    [
                        "client_id",
                        "month",
                        "repayment_status_code",
                        "bill_ntd",
                        "paid_ntd",
                    ]
                ].copy()
                frame["month"] += "-01"
            with cursor.copy(f"COPY staging.{name} FROM STDIN (FORMAT csv)") as copy:
                for offset in range(0, len(frame), 20_000):
                    copy.write(
                        frame.iloc[offset : offset + 20_000].to_csv(
                            index=False, header=False, lineterminator="\n"
                        )
                    )


def _counts(conn, schema, names):
    return {
        name: conn.exec_driver_sql(f"SELECT count(*) FROM {schema}.{name}").scalar_one()
        for name in names
    }


def _replace_core(conn):
    for name in reversed(CORE):
        conn.exec_driver_sql(f"DELETE FROM core.{name}")
    conn.exec_driver_sql(
        "INSERT INTO core.uci_clients SELECT client_id, credit_limit_ntd, sex_code, "
        "education_code, marriage_code, age_years FROM staging.uci_clients"
    )
    conn.exec_driver_sql(
        f"INSERT INTO core.uci_outcomes SELECT client_id, {LABEL} FROM staging.uci_clients"
    )
    for name in CORE[2:]:
        conn.exec_driver_sql(f"INSERT INTO core.{name} SELECT * FROM staging.{name}")
    problems = conn.exec_driver_sql("""
        SELECT count(*) FROM (
          SELECT c.client_id FROM core.uci_clients c
          LEFT JOIN core.uci_monthly_history h USING (client_id)
          GROUP BY c.client_id HAVING count(h.month) <> 6
          UNION ALL
          SELECT l.loan_id FROM core.synthetic_loans l
          LEFT JOIN core.synthetic_schedules s USING (loan_id)
          GROUP BY l.loan_id HAVING count(s.number) <> l.installments
              OR sum(s.due_cents) IS DISTINCT FROM l.principal_cents::numeric
          UNION ALL
          SELECT s.loan_id FROM core.synthetic_schedules s
          JOIN core.synthetic_loans l USING (loan_id)
          LEFT JOIN core.synthetic_payments p USING (loan_id, number)
          WHERE s.due <> l.originated + 30 * s.number
             OR s.number > l.installments
             OR (p.loan_id IS NOT NULL AND
                 (p.paid_cents <> s.due_cents OR p.paid_on < l.originated))
        ) violations
    """).scalar_one()
    if problems:
        raise ValueError("Core relationship or financial reconciliation failed")


def _audit(conn, record):
    values = {**record}
    for name in ("source_counts", "loaded_counts", "checksums"):
        values[name] = json.dumps(values[name])
    conn.execute(
        text("""
        INSERT INTO audit.etl_runs VALUES (
          :run_id, :profile, :manifest_sha256, :started_at, :ended_at,
          :status, CAST(:source_counts AS jsonb), CAST(:loaded_counts AS jsonb),
          :rejected_rows, :error_code, :duration_ms, CAST(:checksums AS jsonb)
        )
    """),
        values,
    )


def run(engine, profile=PROFILE, root=PROJECT_ROOT):
    require_public_profile(profile)
    start = perf_counter()
    record = {
        "run_id": uuid4(),
        "profile": profile,
        "manifest_sha256": None,
        "started_at": datetime.now(UTC),
        "source_counts": {},
        "loaded_counts": {},
        "checksums": {},
        "rejected_rows": 0,
        "error_code": None,
    }

    def finish(status):
        record.update(
            status=status,
            ended_at=datetime.now(UTC),
            duration_ms=round((perf_counter() - start) * 1000),
        )

    try:
        record["manifest_sha256"], frames, record["checksums"] = snapshot(root)
        source = {name: len(frame) for name, frame in frames.items()}
        record["source_counts"] = source
        with engine.begin() as conn:
            conn.exec_driver_sql("SELECT pg_advisory_xact_lock(387486350)")
            _stage(conn, frames)
            if _counts(conn, "staging", TABLES) != source:
                raise ValueError("Staging row reconciliation failed")
            _replace_core(conn)
            loaded = _counts(conn, "core", CORE)
            if loaded != {**source, "uci_outcomes": source["uci_clients"]}:
                raise ValueError("Core row reconciliation failed")
            record["loaded_counts"] = loaded
            finish("committed")
            _audit(conn, record)
    except (SQLAlchemyError, psycopg.Error, ValueError, OSError, KeyError) as error:
        record.update(loaded_counts={}, error_code=type(error).__name__)
        finish("rolled_back")
        try:
            with engine.begin() as conn:
                _audit(conn, record)
        except (SQLAlchemyError, psycopg.Error):
            raise RuntimeError(
                f"ETL failed; audit unavailable ({record['run_id']})"
            ) from None
        raise RuntimeError(
            f"ETL rolled back ({record['run_id']}): {record['error_code']}"
        ) from None
    return record
