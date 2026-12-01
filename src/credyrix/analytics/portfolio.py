"""Portfolio and historical payment metrics at explicit grains."""

import pandas as pd
from statsmodels.stats.proportion import proportion_confint


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def distribution(series):
    values = series.dropna()
    if values.empty:
        return dict.fromkeys(("mean", "median", "p25", "p75"))
    return {
        "mean": float(values.mean()),
        "median": float(values.median()),
        "p25": float(values.quantile(0.25)),
        "p75": float(values.quantile(0.75)),
    }


def read_uci(connection):
    clients = pd.read_sql_query(
        """
        SELECT h.*, o.default_payment_next_month AS outcome
        FROM analytics.uci_client_history h LEFT JOIN core.uci_outcomes o USING (client_id)
        ORDER BY client_id
    """,
        connection,
    )
    months = pd.read_sql_query(
        """
        SELECT * FROM analytics.uci_month_observations ORDER BY client_id, month
    """,
        connection,
    )
    population, history = connection.exec_driver_sql("""
        SELECT (SELECT count(*) FROM core.uci_clients),
               (SELECT count(*) FROM core.uci_monthly_history)
    """).one()
    if (
        len(clients) != population
        or clients.client_id.duplicated().any()
        or len(months) != history
        or months.duplicated(["client_id", "month"]).any()
        or int(clients.history_months.sum()) != history
    ):
        raise ValueError("UCI client and monthly grains failed reconciliation")
    return clients, months


def portfolio(clients, months):
    labels = clients.outcome.dropna()
    return {
        "profile": "uci_public_demo",
        "clients": len(clients),
        "labeled_clients": len(labels),
        "missing_labels": len(clients) - len(labels),
        "label_coverage": ratio(len(labels), len(clients)),
        "observed_defaults": int(labels.sum()),
        "observed_default_share": ratio(int(labels.sum()), len(labels)),
        "credit_limit_ntd": distribution(clients.credit_limit_ntd),
        "monthly_rows": len(months),
        "complete_status_histories": int(clients.status_months.eq(6).sum()),
        "repeated_positive_clients": int(
            (clients.status_months.eq(6) & clients.positive_months.ge(2)).sum()
        ),
        "eligible_paid_bill_rows": int(months.paid_to_prior_bill_proxy.count()),
        "missing_monthly_values": {
            name: int(months[name].isna().sum())
            for name in ("bill_ntd", "paid_ntd", "repayment_status_code")
        },
    }


def segments(clients):
    bands = pd.cut(
        clients.credit_limit_ntd,
        [-float("inf"), 100_000, 250_000, float("inf")],
        labels=["<100k", "100k-<250k", ">=250k"],
        right=False,
    )
    behavior = pd.cut(
        clients.positive_months.where(clients.status_months.eq(6)),
        [-1, 0, 1, 6],
        labels=["zero", "one", "two_or_more"],
    )
    rows = []
    for dimension, values in (
        ("credit_limit_ntd", bands),
        ("positive_months", behavior),
    ):
        names = values.astype("string").fillna("unknown")
        for name, group in clients.groupby(names, sort=True):
            labeled = group.outcome.dropna()
            count = int(labeled.sum())
            low, high = (
                proportion_confint(count, len(labeled), method="wilson")
                if len(labeled)
                else (None, None)
            )
            rows.append(
                {
                    "dimension": dimension,
                    "segment": name,
                    "clients": len(group),
                    "population_share": ratio(len(group), len(clients)),
                    "labeled_clients": len(labeled),
                    "outcomes_1": count,
                    "observed_default_share": ratio(count, len(labeled)),
                    "ci_low": low,
                    "ci_high": high,
                    "median_limit_ntd": distribution(group.credit_limit_ntd)["median"],
                    "median_mean_utilization_proxy": distribution(
                        group.mean_utilization_proxy
                    )["median"],
                }
            )
    return pd.DataFrame(rows)


def payment_behavior(months):
    rows = []
    for month, group in months.groupby("month", sort=True):
        status = group.repayment_status_code
        rows.append(
            {
                "month": month,
                "rows": len(group),
                "known_status": int(status.count()),
                "missing_status": int(status.isna().sum()),
                "positive_status_rows": int(status.gt(0).sum()),
                "underspecified_status_rows": int(status.isin([-2, 0]).sum()),
                "positive_status_share": ratio(
                    int(status.gt(0).sum()), int(status.count())
                ),
                "eligible_paid_bill_rows": int(group.paid_to_prior_bill_proxy.count()),
                **{
                    f"{name}_{stat}": value
                    for name in (
                        "bill_ntd",
                        "paid_ntd",
                        "utilization_proxy",
                        "paid_to_prior_bill_proxy",
                    )
                    for stat, value in distribution(group[name]).items()
                },
            }
        )
    transitions = (
        months.dropna(subset=["prior_contiguous_status", "repayment_status_code"])
        .groupby(["prior_contiguous_status", "repayment_status_code"], sort=True)
        .size()
        .rename("pairs")
        .reset_index()
    )
    return pd.DataFrame(rows), transitions
