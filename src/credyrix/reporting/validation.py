"""Validate aggregate keys, units and reconciliations before serialization."""

from math import isclose

from credyrix.reporting.templates import DEFINITIONS, KEYS

RESTRICTED = {"client_id", "loan_id", "payment_id", "schedule_id", "database_url"}


def validate_tables(tables):
    for name, records in tables.items():
        keys = KEYS[name]
        seen = set()
        for row in records:
            if RESTRICTED & row.keys() or row.get("profile", "") not in (
                "",
                "uci_public_demo",
                "original_synthetic",
            ):
                raise ValueError("Report contains restricted or unsupported data.")
            key = tuple(row[field] for field in keys)
            if None in key or key in seen:
                raise ValueError(f"Invalid grain in {name}.")
            seen.add(key)
    for table, metric, _, numerator, denominator, _ in DEFINITIONS:
        if not numerator:
            continue
        for row in tables.get(table, []):
            n, d, value = row[numerator], row[denominator], row[metric]
            if (
                n < 0
                or d < n
                or (d == 0 and value is not None)
                or (
                    d > 0
                    and (value is None or not isclose(n / d, value, abs_tol=1e-10))
                )
            ):
                raise ValueError(f"Invalid ratio for {table}.{metric}.")
    portfolio = tables.get("portfolio_summary")
    if portfolio:
        for dimension in {
            row["dimension"] for row in tables.get("customer_segments", [])
        }:
            group = [
                row
                for row in tables["customer_segments"]
                if row["dimension"] == dimension
            ]
            for segment_field, summary_field in (
                ("clients", "clients"),
                ("labeled_clients", "labeled_clients"),
                ("outcomes_1", "observed_defaults"),
            ):
                if (
                    sum(row[segment_field] for row in group)
                    != portfolio[0][summary_field]
                ):
                    raise ValueError("Segment populations do not reconcile.")
        if (
            "monthly_payment_metrics" in tables
            and sum(row["rows"] for row in tables["monthly_payment_metrics"])
            != portfolio[0]["monthly_rows"]
        ):
            raise ValueError("Monthly records do not reconcile.")
