"""Build aggregate dashboard views from approved PostgreSQL data."""

import json

import pandas as pd
from sqlalchemy import text

from credyrix.analytics.insights import build
from credyrix.analytics.lending import AS_OF, KEY, lending_metrics, read_lending
from credyrix.analytics.portfolio import distribution, ratio, segments
from credyrix.analytics.reconciliation import query_results, reconcile
from credyrix.analytics.statistics import evaluate


def rows(frame):
    return json.loads(
        frame.to_json(orient="records", date_format="iso", double_precision=12)
    )


def pack(value):
    return json.loads(json.dumps(value, default=str, allow_nan=False))


def portfolio_scope(connection, lower, upper, behavior):
    clauses = {
        "All histories": "TRUE",
        "Zero positive months": "status_months = 6 AND positive_months = 0",
        "One positive month": "status_months = 6 AND positive_months = 1",
        "Two or more positive months": "status_months = 6 AND positive_months >= 2",
        "Incomplete history": "status_months <> 6",
    }
    if lower > upper or behavior not in clauses:
        raise ValueError("Invalid client-scope filter")
    clients = pd.read_sql_query(
        text(f"""
            SELECT h.*, o.default_payment_next_month AS outcome
            FROM analytics.uci_client_history h LEFT JOIN core.uci_outcomes o USING (client_id)
            WHERE h.credit_limit_ntd BETWEEN :lower AND :upper AND ({clauses[behavior]})
            ORDER BY client_id
        """),
        connection,
        params={"lower": lower, "upper": upper},
    )
    if clients.client_id.duplicated().any():
        raise ValueError("Unexpected client-grain expansion")
    observed = clients.outcome.dropna()
    return pack(
        {
            "clients": len(clients),
            "labeled": len(observed),
            "default_share": float(observed.mean()) if len(observed) else None,
            "segments": rows(segments(clients)),
        }
    )


def lending_scope(connection, scope):
    loans, schedules, payments = read_lending(connection)
    if scope not in {
        "All loans",
        "Loans with overdue schedules",
        "Loans without overdue schedules",
    }:
        raise ValueError("Invalid synthetic filter")
    if scope != "All loans":
        paid = payments.loc[payments.paid_on.le(AS_OF)].groupby(KEY).paid_cents.sum()
        details = schedules.join(paid.rename("credited"), on=KEY)
        overdue = details.loc[
            details.due.lt(AS_OF) & details.credited.fillna(0).lt(details.due_cents),
            "loan_id",
        ]
        matches = loans.loan_id.isin(overdue)
        loans = loans.loc[
            matches if scope == "Loans with overdue schedules" else ~matches
        ]
        schedules = schedules.loc[schedules.loan_id.isin(loans.loan_id)]
        payments = payments.loc[payments.loan_id.isin(loans.loan_id)]
    result = lending_metrics(loans, schedules, payments)
    result["recorded_payments"] = int(payments.paid_on.le(AS_OF).sum())
    return result


def collect(connection):
    clients = pd.read_sql_query(
        "SELECT h.*, o.default_payment_next_month AS outcome "
        "FROM analytics.uci_client_history h LEFT JOIN core.uci_outcomes o USING (client_id)",
        connection,
    )
    measures = ("bill_ntd", "paid_ntd", "utilization_proxy", "paid_to_prior_bill_proxy")
    stats = ", ".join(
        f"avg({name}) AS {name}_mean, "
        + ", ".join(
            f"percentile_cont({quantile}) WITHIN GROUP (ORDER BY {name}) AS {name}_{label}"
            for label, quantile in (("median", 0.5), ("p25", 0.25), ("p75", 0.75))
        )
        for name in measures
    )
    monthly = pd.read_sql_query(
        f"""
        SELECT month, count(*) AS rows, count(repayment_status_code) AS known_status,
               count(*) - count(repayment_status_code) AS missing_status,
               count(*) FILTER (WHERE repayment_status_code > 0) AS positive_status_rows,
               count(*) FILTER (WHERE repayment_status_code IN (-2, 0)) AS underspecified_status_rows,
               count(*) FILTER (WHERE repayment_status_code > 0)::float
                   / nullif(count(repayment_status_code), 0) AS positive_status_share,
               count(paid_to_prior_bill_proxy) AS eligible_paid_bill_rows,
               {stats}
        FROM analytics.uci_month_observations GROUP BY month ORDER BY month
        """,
        connection,
    )
    statuses = pd.read_sql_query(
        "SELECT month, repayment_status_code, count(*) AS rows "
        "FROM core.uci_monthly_history WHERE repayment_status_code IS NOT NULL "
        "GROUP BY month, repayment_status_code ORDER BY month, repayment_status_code",
        connection,
    )
    transitions_by_month = pd.read_sql_query(
        "SELECT month, prior_contiguous_status, repayment_status_code, count(*) AS pairs "
        "FROM analytics.uci_month_observations "
        "WHERE prior_contiguous_status IS NOT NULL AND repayment_status_code IS NOT NULL "
        "GROUP BY month, prior_contiguous_status, repayment_status_code "
        "ORDER BY month, prior_contiguous_status, repayment_status_code",
        connection,
    )
    missing = (
        connection.exec_driver_sql(
            "SELECT count(*) AS rows, count(*)-count(bill_ntd) AS bill_ntd, "
            "count(*)-count(paid_ntd) AS paid_ntd, "
            "count(*)-count(repayment_status_code) AS repayment_status_code "
            "FROM core.uci_monthly_history"
        )
        .mappings()
        .one()
    )
    if (
        clients.client_id.duplicated().any()
        or int(clients.history_months.sum()) != missing["rows"]
    ):
        raise ValueError("UCI client and monthly grains failed reconciliation")
    labels = clients.outcome.dropna()
    overview = {
        "profile": "uci_public_demo",
        "clients": len(clients),
        "labeled_clients": len(labels),
        "missing_labels": len(clients) - len(labels),
        "label_coverage": ratio(len(labels), len(clients)),
        "observed_defaults": int(labels.sum()),
        "observed_default_share": ratio(int(labels.sum()), len(labels)),
        "credit_limit_ntd": distribution(clients.credit_limit_ntd),
        "monthly_rows": int(missing["rows"]),
        "complete_status_histories": int(clients.status_months.eq(6).sum()),
        "repeated_positive_clients": int(
            (clients.status_months.eq(6) & clients.positive_months.ge(2)).sum()
        ),
        "eligible_paid_bill_rows": int(monthly.eligible_paid_bill_rows.sum()),
        "missing_monthly_values": {
            name: int(missing[name])
            for name in ("bill_ntd", "paid_ntd", "repayment_status_code")
        },
    }
    grouped = segments(clients)
    lending = lending_scope(connection, "All loans")
    statistical = evaluate(clients)
    transitions = transitions_by_month.groupby(
        ["prior_contiguous_status", "repayment_status_code"], as_index=False
    ).pairs.sum()
    reconcile(
        query_results(connection), overview, grouped, monthly, transitions, lending
    )

    audits = (
        connection.exec_driver_sql("""
        SELECT status, ended_at AT TIME ZONE 'UTC' AS ended_utc,
               source_counts, loaded_counts, rejected_rows, duration_ms
        FROM audit.etl_runs WHERE profile = 'uci_public_demo'
        ORDER BY ended_at DESC, run_id DESC LIMIT 5
    """)
        .mappings()
        .all()
    )
    latest = (
        connection.exec_driver_sql("""
        SELECT manifest_sha256, ended_at AT TIME ZONE 'UTC' AS snapshot_utc
        FROM audit.etl_runs WHERE profile = 'uci_public_demo' AND status = 'committed'
        ORDER BY ended_at DESC, run_id DESC LIMIT 1
    """)
        .mappings()
        .one()
    )
    return pack(
        {
            "portfolio": overview,
            "segments": rows(grouped),
            "monthly": rows(monthly),
            "statuses": rows(statuses),
            "transitions": rows(transitions_by_month),
            "synthetic": lending,
            "insights": build(overview, grouped, monthly, lending, statistical),
            "audit": [dict(row) for row in audits],
            "latest": dict(latest),
            "bounds": [
                int(clients.credit_limit_ntd.min()),
                int(clients.credit_limit_ntd.max()),
            ],
        }
    )


def payment_scope(bundle, start, end):
    selected = [row for row in bundle["monthly"] if start <= row["month"] <= end]
    periods = {row["month"] for row in selected}
    return (
        selected,
        [row for row in bundle["statuses"] if row["month"] in periods],
        [
            row
            for row in bundle["transitions"]
            if row["month"] in periods and row["month"] > start
        ],
    )
