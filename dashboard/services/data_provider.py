"""Explicit offline and read-only database providers. No fallback data."""

import json
from contextlib import contextmanager
from hashlib import sha256

import pandas as pd
import streamlit as st
import yaml
from sqlalchemy.exc import SQLAlchemyError

from credyrix.config import PROJECT_ROOT
from credyrix.database.connection import database, database_url
from credyrix.ingestion.source import inventory
from dashboard.services import analytics_service

MODES = {"snapshot": "Saved data", "postgresql": "Connected data"}


class DataUnavailable(RuntimeError):
    """Public-safe dashboard error."""


def settings(root=PROJECT_ROOT):
    return yaml.safe_load((root / "configs/dashboard.yaml").read_text(encoding="utf-8"))


def verified_json(relative, root=PROJECT_ROOT):
    path = root / relative
    try:
        policy = json.loads(
            (root / "configs/publication_allowlist.json").read_text(encoding="utf-8")
        )
        content = path.read_bytes()
        if sha256(content).hexdigest() != policy["artifact_sha256"].get(relative):
            raise DataUnavailable(
                "The selected evidence file failed checksum verification."
            )
        return json.loads(content)
    except (OSError, KeyError, ValueError) as error:
        raise DataUnavailable(
            "The selected evidence file is missing or unreadable."
        ) from error


@contextmanager
def read_transaction():
    try:
        with database() as engine, engine.begin() as conn:
            conn.exec_driver_sql(
                "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
            )
            conn.exec_driver_sql("SET LOCAL statement_timeout = '90s'")
            yield conn
    except (SQLAlchemyError, pd.errors.DatabaseError, ValueError) as error:
        cause = getattr(error, "orig", error)
        detail = str(cause).lower()
        state = getattr(cause, "sqlstate", None)
        message = "PostgreSQL is unavailable or did not pass the approved data checks. Try again or select Saved data."
        if "certificate" in detail or "sslrootcert" in detail:
            message = "Connected data could not verify the database TLS certificate. Check the hosted certificate configuration."
        elif state == "28P01" or "password authentication failed" in detail:
            message = "Connected data authentication failed. Check the read-only database credentials in app secrets."
        elif state == "42501" or "permission denied" in detail:
            message = "The connected data role does not have permission to read the required data."
        raise DataUnavailable(message) from None


def database_revision():
    try:
        url = database_url()
    except ValueError as error:
        raise DataUnavailable(
            "Set CREDYRIX_DATABASE_URL to enable PostgreSQL mode."
        ) from error
    identity = sha256(url.render_as_string(hide_password=False).encode()).hexdigest()
    return cached_database_revision(identity)


@st.cache_data(ttl=30, max_entries=8, show_spinner=False)
def cached_database_revision(identity):
    url = database_url()
    if (
        sha256(url.render_as_string(hide_password=False).encode()).hexdigest()
        != identity
    ):
        raise DataUnavailable("Database configuration changed. Please try again.")
    with read_transaction() as conn:
        return (url.host, url.port, url.database, *source_revision(conn))


def source_revision(conn):
    row = conn.exec_driver_sql("""
        SELECT manifest_sha256, ended_at FROM audit.etl_runs
        WHERE status = 'committed' AND profile = 'uci_public_demo'
        ORDER BY ended_at DESC, run_id DESC LIMIT 1
    """).one_or_none()
    path = settings()["source_manifest"]
    verified_json(path)
    approved = inventory(PROJECT_ROOT / path)["sha256"]
    if row is None or row[0] != approved:
        raise DataUnavailable("PostgreSQL does not contain the approved UCI snapshot.")
    return tuple(row)


@st.cache_data(ttl=900, max_entries=32, show_spinner=False)
def load_database(revision, version):
    with read_transaction() as conn:
        if (
            source_revision(conn) != revision[-2:]
            or version != settings()["snapshot_version"]
        ):
            raise DataUnavailable(
                "Database evidence changed. Refresh the page and try again."
            )
        return analytics_service.collect(conn)


def load(mode):
    if mode == "postgresql":
        return load_database(database_revision(), settings()["snapshot_version"])
    if mode != "snapshot":
        raise DataUnavailable("Unknown dashboard data mode.")
    try:
        config = settings()
        data = verified_json(config["snapshot_path"])
        verified_json(config["source_manifest"])
        if (
            data["version"] != config["snapshot_version"]
            or data["snapshot_date"] != config["snapshot_date"]
            or data["latest"]["manifest_sha256"]
            != inventory(PROJECT_ROOT / config["source_manifest"])["sha256"]
        ):
            raise DataUnavailable(
                "Snapshot provenance does not match dashboard configuration."
            )
        return data
    except (OSError, KeyError, ValueError) as error:
        raise DataUnavailable(
            "The verified offline dashboard snapshot is unavailable."
        ) from error


@st.cache_data(ttl=900, max_entries=32, show_spinner=False)
def filtered_portfolio(revision, lower, upper, behavior):
    with read_transaction() as conn:
        if source_revision(conn) != revision[-2:]:
            raise DataUnavailable(
                "Database evidence changed. Refresh the page and try again."
            )
        return analytics_service.portfolio_scope(conn, lower, upper, behavior)


@st.cache_data(ttl=900, max_entries=16, show_spinner=False)
def filtered_lending(revision, scope):
    with read_transaction() as conn:
        if source_revision(conn) != revision[-2:]:
            raise DataUnavailable(
                "Database evidence changed. Refresh the page and try again."
            )
        return analytics_service.lending_scope(conn, scope)
