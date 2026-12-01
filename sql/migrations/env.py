"""Alembic connection setup."""

from alembic import context

from credyrix.database.connection import database

with database() as engine, engine.connect() as connection:
    context.configure(connection=connection)
    with context.begin_transaction():
        context.run_migrations()
