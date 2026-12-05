"""Environment-based PostgreSQL connection lifecycle."""

import os
from contextlib import contextmanager

import certifi
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError


def database_url(variable="CREDYRIX_DATABASE_URL"):
    value = os.environ.get(variable)
    if not value:
        raise ValueError(f"Set {variable} to a PostgreSQL psycopg URL")
    try:
        url = make_url(value)
    except ArgumentError:
        raise ValueError(f"{variable} is not a valid database URL") from None
    if url.drivername in ("postgres", "postgresql"):
        url = url.set(drivername="postgresql+psycopg")
    if url.drivername != "postgresql+psycopg" or not url.database:
        raise ValueError(f"{variable} must use postgresql+psycopg and name a database")
    if url.query.get("sslrootcert") == "system":
        url = url.update_query_dict({"sslrootcert": certifi.where()})
    return url


@contextmanager
def database(variable="CREDYRIX_DATABASE_URL"):
    engine = create_engine(
        database_url(variable), pool_pre_ping=True, hide_parameters=True
    )
    try:
        yield engine
    finally:
        engine.dispose()


def health(engine):
    with engine.connect() as connection:
        return connection.execute(text("SHOW server_version")).scalar_one()
