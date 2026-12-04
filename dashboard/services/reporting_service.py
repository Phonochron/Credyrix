"""Collect reporting scopes from the verified dashboard providers."""

from datetime import date

import yaml

from credyrix import __version__
from credyrix.config import PROJECT_ROOT
from credyrix.reporting.excel import write_workbook
from credyrix.reporting.exports import csv_files, json_bytes, zip_bytes
from credyrix.reporting.manifest import manifest
from credyrix.reporting.templates import BI_TABLES, DEFINITIONS, REPORTS
from credyrix.reporting.validation import validate_tables
from dashboard.services.analytics_service import payment_scope, rows
from dashboard.services.data_provider import (
    MODES,
    database_revision,
    filtered_lending,
    filtered_portfolio,
    load,
    settings,
)
from dashboard.services.model_service import reference


def reporting_settings(path=PROJECT_ROOT / "configs/reporting.yaml"):
    try:
        config = yaml.safe_load(path.read_text(encoding="utf-8"))
        valid = (
            isinstance(config, dict)
            and type(config.get("schema_version")) is int
            and config["schema_version"] == 1
            and config.get("profile") == "uci_public_demo"
            and date.fromisoformat(config["period_start"])
            <= date.fromisoformat(config["period_end"])
            and isinstance(config.get("attribution"), str)
            and bool(config["attribution"].strip())
        )
    except (OSError, ValueError, TypeError, KeyError, yaml.YAMLError):
        valid = False
    if not valid:
        raise ValueError("Reporting configuration is invalid.")
    return config


def report_data(mode, report, *, months=None, limits=None, loan_scope=None):
    if mode not in MODES or report not in REPORTS:
        raise ValueError("Unknown data provider or report type.")
    if months is not None and report != "payments":
        raise ValueError("A date range requires a payment report.")
    if limits is not None and (mode != "postgresql" or report != "portfolio"):
        raise ValueError(
            "Select Connected data to filter the portfolio by credit limit."
        )
    if loan_scope is not None and (mode != "postgresql" or report != "synthetic"):
        raise ValueError(
            "Select Connected data to filter simulated loans by payment status."
        )

    if limits is not None and (
        len(limits) != 2
        or any(type(limit) is not int for limit in limits)
        or limits[0] > limits[1]
    ):
        raise ValueError("Credit limits must be integer NTD values in ascending order.")
    config = reporting_settings()
    model = reference() if report in ("model", "executive") else None
    data = load(mode)
    dates = [row["month"][:10] for row in data["monthly"]]
    if (dates[0], dates[-1]) != (config["period_start"], config["period_end"]):
        raise ValueError("Report period does not match the verified data.")
    if months is not None and (
        len(months) != 2
        or any(month not in dates for month in months)
        or months[0] > months[1]
    ):
        raise ValueError("Use full observation month dates, in chronological order.")
    first, last = months or (dates[0], dates[-1])
    periods = {row["month"][:10]: row["month"] for row in data["monthly"]}
    monthly, statuses, transitions = payment_scope(data, periods[first], periods[last])
    monthly, statuses, transitions = (
        [{**row, "month": row["month"][:10]} for row in records]
        for records in (monthly, statuses, transitions)
    )
    portfolio = {k: v for k, v in data["portfolio"].items() if not isinstance(v, dict)}
    portfolio.update(
        {
            f"credit_limit_ntd_{k}": v
            for k, v in data["portfolio"]["credit_limit_ntd"].items()
        }
    )
    segments = data["segments"]
    synthetic = dict(data["synthetic"])
    quality = next(
        (entry for entry in data["audit"] if entry["status"] == "committed"), None
    )
    if quality is None:
        raise ValueError("No committed source counts are available for reporting.")
    synthetic["total_payment_records"] = quality["source_counts"]["synthetic_payments"]
    if limits is not None:
        result = filtered_portfolio(database_revision(), *limits, "All histories")
        segments = result["segments"]
        portfolio = {
            "profile": config["profile"],
            "clients": result["clients"],
            "labeled_clients": result["labeled"],
            "observed_defaults": sum(
                row["outcomes_1"]
                for row in segments
                if row["dimension"] == "credit_limit_ntd"
            ),
            "observed_default_share": result["default_share"],
        }
    if loan_scope not in (None, "All loans"):
        synthetic = filtered_lending(database_revision(), loan_scope)
    metadata = {
        "report": report,
        "report_version": __version__,
        "schema_version": config["schema_version"],
        "source_mode": mode,
        "source_version": settings()["snapshot_version"],
        "source_manifest_sha256": data["latest"]["manifest_sha256"],
        "source_evidence_date": data.get("snapshot_date")
        if mode == "snapshot"
        else data["latest"]["snapshot_utc"],
        "dataset_profile": config["profile"],
        "uci_month_start": first,
        "uci_month_end": last,
        "synthetic_cutoff": synthetic["as_of"],
        "population": "Frozen historical internal holdout"
        if report == "model"
        else "Approved public population; see scope filters",
        "credit_limit_scope_ntd": limits,
        "loan_scope": loan_scope,
        "attribution": config["attribution"],
        "limitations": "Educational only. Historical Taiwan sample. Synthetic loans are independent. Model has no external validation.",
    }
    model_rows = []
    if model is not None:
        metrics = {
            k: v for k, v in model["test"].items() if isinstance(v, (int, float))
        }
        metrics.update(
            dummy_average_precision=model["dummy"]["average_precision"],
            test_clients=model["splits"]["test"]["rows"],
            threshold=model["threshold"],
        )
        model_rows = [{"metric": key, "value": value} for key, value in metrics.items()]
    tables = {
        "executive_summary": [
            {"metric": "Observed defaults", "value": portfolio["observed_defaults"]},
            {"metric": "Labeled clients", "value": portfolio["labeled_clients"]},
            {
                "metric": "Observed default share",
                "value": portfolio["observed_default_share"],
            },
            {"metric": "Monthly observations", "value": portfolio["monthly_rows"]},
        ]
        if report == "executive"
        else [],
        "portfolio_summary": [portfolio],
        "customer_segments": segments,
        "monthly_payment_metrics": monthly,
        "repayment_status_distribution": statuses,
        "repayment_transitions": transitions,
        "synthetic_lending_metrics": [synthetic],
        "model_evaluation": model_rows,
        "business_insights": data["insights"],
        "data_quality": [
            {
                "table": k,
                "source_rows": v,
                "loaded_rows": quality["loaded_counts"].get(k),
                "run_status": quality["status"],
            }
            for k, v in quality["source_counts"].items()
        ],
    }
    if report == "executive":
        tables["statistical_analysis"] = statistical_evidence(mode, data)
    selected = {key: tables[key] for key in REPORTS[report]}
    validate_tables(selected)
    fields = ("table", "metric", "unit", "numerator", "denominator", "aggregation")
    selected["metric_dictionary"] = [
        dict(zip(fields, line, strict=True))
        for line in DEFINITIONS
        if line[0] in selected
    ]
    selected["report_metadata"] = [
        {"field": k, "value": v} for k, v in metadata.items()
    ]
    return selected, metadata


def statistical_evidence(mode, data):
    if mode == "postgresql":
        from credyrix.analytics.portfolio import read_uci
        from credyrix.analytics.statistics import evaluate
        from dashboard.services.data_provider import read_transaction, source_revision

        with read_transaction() as connection:
            if source_revision(connection)[0] != data["latest"]["manifest_sha256"]:
                raise ValueError("Statistical source differs from the approved report.")
            clients, _ = read_uci(connection)
        return rows(evaluate(clients))
    return [
        {
            "hypothesis": item["evidence"],
            "finding": item["finding"],
            "limitations": item["limitations"],
        }
        for item in data["insights"]
        if item["evidence"].startswith("H")
    ]


def report_files(tables, metadata, output):
    name = f"credyrix-{metadata['report']}"
    if output == "xlsx":
        files = {f"{name}.xlsx": write_workbook(tables)}
    elif output == "csv":
        files = {f"{name}.zip": zip_bytes(csv_files(tables))}
    elif output == "json":
        files = {f"{name}.json": json_bytes(tables)}
    else:
        raise ValueError("Unsupported report format.")
    return {**files, "manifest.json": manifest(files, metadata)}


def bi_files(mode, output="csv"):
    base, metadata = report_data(mode, "executive")
    payments, _ = report_data(mode, "payments")
    tables = {key: (base | payments)[key] for key in BI_TABLES}
    validate_tables(tables)
    fields = ("table", "metric", "unit", "numerator", "denominator", "aggregation")
    tables["metric_dictionary"] = [
        dict(zip(fields, line, strict=True))
        for line in DEFINITIONS
        if line[0] in BI_TABLES
    ]
    if output == "csv":
        files = csv_files(tables)
    elif output == "json":
        files = {"bi_aggregates.json": json_bytes(tables)}
    else:
        raise ValueError("Unsupported BI export format.")
    return {**files, "manifest.json": manifest(files, {**metadata, "report": "bi"})}
