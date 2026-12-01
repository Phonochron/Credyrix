"""Reproduce the public Phase 3 aggregates and executive report."""

import json

from credyrix.analytics.insights import build, executive_report
from credyrix.analytics.lending import lending_metrics, read_lending
from credyrix.analytics.portfolio import payment_behavior, portfolio, read_uci, segments
from credyrix.analytics.reconciliation import query_results, reconcile
from credyrix.analytics.statistics import evaluate
from credyrix.config import PROJECT_ROOT
from credyrix.database.connection import database
from credyrix.database.etl import snapshot


def run():
    manifest_id, _, _ = snapshot()
    with database() as engine, engine.begin() as conn:
        conn.exec_driver_sql(
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
        )
        loaded_snapshot = conn.exec_driver_sql("""
            SELECT manifest_sha256 FROM audit.etl_runs
            WHERE status = 'committed' AND profile = 'uci_public_demo'
            ORDER BY ended_at DESC, run_id DESC LIMIT 1
        """).scalar_one()
        if loaded_snapshot != manifest_id:
            raise ValueError("Database does not identify the verified public snapshot")
        clients, months = read_uci(conn)
        overview = portfolio(clients, months)
        grouped = segments(clients)
        monthly, transitions = payment_behavior(months)
        lending = lending_metrics(*read_lending(conn))
        results = evaluate(clients)
        reconcile(query_results(conn), overview, grouped, monthly, transitions, lending)

    metrics = PROJECT_ROOT / "artifacts/metrics"
    metrics.mkdir(parents=True, exist_ok=True)
    observations = build(overview, grouped, monthly, lending, results)
    for name, value in (
        ("portfolio_metrics", overview),
        ("synthetic_lending_metrics", lending),
        ("business_insights", observations),
    ):
        (metrics / f"{name}.json").write_text(
            json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8"
        )
    for name, frame in (
        ("customer_segments", grouped),
        ("monthly_payment_metrics", monthly),
        ("repayment_transitions", transitions),
        ("statistical_test_results", results),
    ):
        frame.to_csv(metrics / f"{name}.csv", index=False, lineterminator="\n")
    report = PROJECT_ROOT / "reports/business/executive_business_report.md"
    report.write_text(executive_report(observations), encoding="utf-8")
    print(
        f"Verified public manifest {manifest_id}; wrote {len(observations)} insights."
    )


if __name__ == "__main__":
    run()
