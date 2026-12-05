"""Database configuration and restricted-profile guards."""

import certifi
import pytest

from credyrix.database.connection import database_url
from credyrix.database.etl import require_public_profile


def test_database_configuration(monkeypatch):
    monkeypatch.delenv("CREDYRIX_DATABASE_URL", raising=False)
    with pytest.raises(ValueError, match="Set CREDYRIX"):
        database_url()
    monkeypatch.setenv("CREDYRIX_DATABASE_URL", "sqlite:///test.db")
    with pytest.raises(ValueError, match="postgresql"):
        database_url()
    monkeypatch.setenv(
        "CREDYRIX_DATABASE_URL", "postgresql+psycopg://local@127.0.0.1/demo"
    )
    assert database_url().database == "demo"


@pytest.mark.parametrize("scheme", ["postgres", "postgresql", "postgresql+psycopg"])
def test_neon_connection_schemes_preserve_tls(monkeypatch, scheme):
    monkeypatch.setenv(
        "CREDYRIX_DATABASE_URL",
        f"{scheme}://user:password@host/demo?sslmode=verify-full",
    )
    url = database_url()
    assert url.drivername == "postgresql+psycopg"
    assert url.query["sslmode"] == "verify-full"


def test_system_certificate_uses_bundled_ca_without_weakening_tls(monkeypatch):
    monkeypatch.setenv(
        "CREDYRIX_DATABASE_URL",
        "postgresql://user:password@host/demo?sslmode=verify-full&sslrootcert=system",
    )
    url = database_url()
    assert url.query["sslrootcert"] == certifi.where()
    assert url.query["sslmode"] == "verify-full"


def test_etl_rejects_restricted_and_unknown_profile():
    require_public_profile("uci_public_demo")
    for profile in ("home_credit_research", "unknown"):
        with pytest.raises(ValueError, match="only uci_public_demo"):
            require_public_profile(profile)
