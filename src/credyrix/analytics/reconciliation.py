"""Run the reviewed SQL inventory and independently reconcile Python metrics."""

from math import isclose

from credyrix.config import PROJECT_ROOT


def query_results(connection):
    path = PROJECT_ROOT / "sql/analytics/phase_03_business.sql"
    return [
        (
            part.splitlines()[0][3:],
            [dict(row) for row in connection.exec_driver_sql(part).mappings()],
        )
        for query in path.read_text().split(";")
        if (part := query.strip())
    ]


def reconcile(results, portfolio, segments, monthly, transitions, lending):
    (
        _,
        limit,
        statuses,
        behavior,
        pairs,
        eligibility,
        medians,
        maturity,
        timely,
        overdue,
    ) = [rows for _, rows in results]

    def same(observed, expected):
        if observed != expected:
            raise ValueError("Independent SQL and Python analytics disagree")

    for key, value in results[0][1][0].items():
        same(int(value), portfolio[key])
    for key, value in limit[0].items():
        if not isclose(float(value), portfolio["credit_limit_ntd"][key]):
            raise ValueError(f"Credit-limit {key} SQL reconciliation failed")

    def compare(rows, frame, key, fields):
        observed = frame.set_index(key)
        for row in rows:
            for field in fields:
                same(row[field], observed.at[row[key], field])

    compare(
        statuses,
        monthly,
        "month",
        ("rows", "known_status", "positive_status_rows", "underspecified_status_rows"),
    )
    compare(eligibility, monthly, "month", ("eligible_paid_bill_rows",))
    compare(
        behavior,
        segments[segments.dimension.eq("positive_months")],
        "segment",
        ("clients", "labeled_clients", "outcomes_1"),
    )
    same(sum(row["pairs"] for row in pairs), int(transitions.pairs.sum()))
    for row in medians:
        measurement = monthly.set_index("month").loc[row["month"]]
        same(row["bill_median_ntd"], measurement.bill_ntd_median)
        same(row["paid_median_ntd"], measurement.paid_ntd_median)
        if not isclose(row["utilization_median"], measurement.utilization_proxy_median):
            raise ValueError("Monthly utilization SQL reconciliation failed")
    for row in (maturity[0], timely[0], overdue[0]):
        for key, value in row.items():
            same(int(value) if value is not None else None, lending[key])
