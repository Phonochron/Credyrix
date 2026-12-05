"""Exercise the Streamlit UI and provider failure states."""

import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from credyrix.config import PROJECT_ROOT
from credyrix.ingestion.source import inventory
from dashboard.components.kpi_cards import percentage
from dashboard.services.analytics_service import payment_scope
from dashboard.services.data_provider import DataUnavailable, load, verified_json
from dashboard.services.model_service import evidence, scenario, trusted_model

PAGES = {
    "overview": "Executive overview",
    "portfolio": "UCI portfolio",
    "payments": "Payment intelligence",
    "lending_operations": "Synthetic lending simulation",
    "credit_risk": "Credit risk demo",
    "model_performance": "Model performance lab",
    "data_governance": "Data governance",
    "business_insights": "Business insights",
}


@pytest.mark.parametrize(("name", "title"), PAGES.items())
def test_snapshot_page_renders(name, title, monkeypatch, tmp_path):
    monkeypatch.setenv("CREDYRIX_DASHBOARD_MODEL_ROOT", str(tmp_path))
    page = AppTest.from_file(
        PROJECT_ROOT / f"dashboard/views/{name}.py", default_timeout=45
    ).run()
    assert not page.exception
    assert not page.error
    assert page.title[0].value == title
    if name == "credit_risk":
        assert "Inference is disabled" in page.warning[0].value


def test_entry_renders_verified_mode(monkeypatch):
    monkeypatch.delenv("CREDYRIX_DATABASE_URL", raising=False)
    page = AppTest.from_file(
        PROJECT_ROOT / "dashboard/app.py", default_timeout=45
    ).run()
    assert not page.exception
    assert page.title[0].value == PAGES["overview"]
    assert any("Saved data" in item.value for item in page.caption)
    assert page.radio(key="active_data_mode").options == ["Saved data"]


@pytest.mark.parametrize(
    ("path", "title"),
    [
        ("views/business_insights.py", "Business insights"),
        ("views/credit_risk.py", "Credit risk demo"),
        ("views/reporting_center.py", "Reporting center"),
    ],
)
def test_navigation_from_entrypoint(path, title, monkeypatch):
    monkeypatch.delenv("CREDYRIX_DATABASE_URL", raising=False)
    page = AppTest.from_file(
        PROJECT_ROOT / "dashboard/app.py", default_timeout=45
    ).run()
    page.switch_page(path).run()
    assert not page.exception
    assert page.title[0].value == title


def test_mode_never_falls_back(monkeypatch):
    monkeypatch.delenv("CREDYRIX_DATABASE_URL", raising=False)
    with pytest.raises(DataUnavailable, match="CREDYRIX_DATABASE_URL"):
        load("postgresql")
    with pytest.raises(DataUnavailable, match="Unknown"):
        load("home_credit_research")
    monkeypatch.setenv(
        "CREDYRIX_DATABASE_URL",
        "postgresql+psycopg://unreachable@127.0.0.1:1/none?connect_timeout=2",
    )
    with pytest.raises(DataUnavailable, match="PostgreSQL is unavailable"):
        load("postgresql")


def test_pandas_database_error_is_sanitized(monkeypatch):
    from contextlib import contextmanager

    import pandas as pd

    from dashboard.services.data_provider import read_transaction

    @contextmanager
    def failed_database():
        raise pd.errors.DatabaseError("private connection details")
        yield

    monkeypatch.setattr("dashboard.services.data_provider.database", failed_database)
    with pytest.raises(DataUnavailable) as caught, read_transaction():
        pass
    assert "private connection details" not in str(caught.value)
    assert caught.value.__suppress_context__


@pytest.mark.parametrize(
    ("detail", "expected"),
    [
        ("certificate verify failed; password=secret", "TLS certificate"),
        ("password authentication failed; password=secret", "authentication failed"),
        ("permission denied; password=secret", "does not have permission"),
    ],
)
def test_database_error_diagnostics_hide_secrets(monkeypatch, detail, expected):
    from contextlib import contextmanager

    import pandas as pd

    from dashboard.services.data_provider import read_transaction

    @contextmanager
    def failed_database():
        raise pd.errors.DatabaseError(detail)
        yield

    monkeypatch.setattr("dashboard.services.data_provider.database", failed_database)
    with pytest.raises(DataUnavailable) as caught, read_transaction():
        pass
    assert expected in str(caught.value)
    assert "password=secret" not in str(caught.value)


def test_revision_cache_tracks_database_configuration(monkeypatch):
    from contextlib import contextmanager

    from dashboard.services import data_provider

    calls = []

    @contextmanager
    def transaction():
        calls.append(1)
        yield object()

    monkeypatch.setattr(data_provider, "read_transaction", transaction)
    monkeypatch.setattr(data_provider, "source_revision", lambda _: ("manifest", 1))
    data_provider.cached_database_revision.clear()
    monkeypatch.setenv("CREDYRIX_DATABASE_URL", "postgresql+psycopg://user@host/db")
    first = data_provider.database_revision()
    assert data_provider.database_revision() == first
    assert len(calls) == 1
    monkeypatch.setenv("CREDYRIX_DATABASE_URL", "postgresql+psycopg://other@host/db")
    assert data_provider.database_revision() == first
    assert len(calls) == 2
    data_provider.cached_database_revision.clear()


def test_verified_json_rejects_tampering(tmp_path):
    file = tmp_path / "evidence.json"
    file.write_text('{"version":"one"}')
    (tmp_path / "configs").mkdir()
    policy = tmp_path / "configs/publication_allowlist.json"
    policy.write_text(
        json.dumps({"artifact_sha256": {"evidence.json": inventory(file)["sha256"]}})
    )
    assert verified_json("evidence.json", tmp_path)["version"] == "one"
    file.write_text('{"version":"two"}')
    with pytest.raises(DataUnavailable, match="checksum"):
        verified_json("evidence.json", tmp_path)
    policy.write_text(
        json.dumps({"artifact_sha256": {"evidence.json": inventory(file)["sha256"]}})
    )
    assert verified_json("evidence.json", tmp_path)["version"] == "two"


def test_snapshot_grain_and_filter():
    bundle = load("snapshot")
    portfolio = bundle["portfolio"]
    assert (
        portfolio["observed_defaults"] / portfolio["labeled_clients"]
        == portfolio["observed_default_share"]
    )
    assert sum(row["rows"] for row in bundle["monthly"]) == portfolio["monthly_rows"]
    month = bundle["monthly"][1]["month"]
    months, statuses, transitions = payment_scope(bundle, month, month)
    assert (
        len(months) == 1 and sum(row["rows"] for row in statuses) == months[0]["rows"]
    )
    assert transitions == []
    assert payment_scope(bundle, "2000", "2001") == ([], [], [])
    assert percentage(None) == "Not available"
    assert bundle["synthetic"]["profile"] == "original_synthetic"
    assert portfolio["profile"] == "uci_public_demo"


def test_metadata_and_frozen_performance(tmp_path):
    with pytest.raises(DataUnavailable, match="verified local"):
        trusted_model(tmp_path)
    with pytest.raises(ValueError, match="approved"):
        scenario("arbitrary borrower")
    report = evidence()
    assert report["development"]["selected"] == "E05"
    selected = report["test"]["selected"]
    assert (
        sum(selected[key] for key in ("tn", "fp", "fn", "tp"))
        == report["test"]["test_rows"]
    )
    assert len(report["development"]["experiments"]) == 7
    assert len(report["test"]["roc"]["fpr"]) == len(report["test"]["roc"]["tpr"])
    assert Path("dashboard/snapshots/model_evidence.json").is_file()


def test_model_checksum_precedes_deserialization(tmp_path, monkeypatch):
    from dashboard.services import model_service

    path = tmp_path / "corrupt.joblib"
    path.write_bytes(b"not a trusted model")
    monkeypatch.setattr(
        model_service.joblib,
        "load",
        lambda _: pytest.fail("unverified bytes reached joblib"),
    )
    with pytest.raises(ValueError, match="fingerprint"):
        model_service.cached_model(path, "0" * 64)


def test_model_schema_mismatch_precedes_deserialization(tmp_path, monkeypatch):
    from dashboard.services import model_service

    metadata = tmp_path / "artifacts/experiments/model_freeze.json"
    metadata.parent.mkdir(parents=True)
    approved = model_service.reference()
    metadata.write_text(
        json.dumps(
            {
                **approved,
                "schema": ["wrong_feature"],
                "preprocessing": {
                    "imputer": "training median",
                    "steps": ["impute", "model"],
                },
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(
        model_service, "inventory", lambda _: {"sha256": approved["model_sha256"]}
    )
    monkeypatch.setattr(
        model_service,
        "cached_model",
        lambda *_: pytest.fail("incompatible model reached deserialization"),
    )
    with pytest.raises(DataUnavailable, match="verified local"):
        trusted_model(tmp_path)
