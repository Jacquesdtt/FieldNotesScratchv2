from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import URL, create_engine, event, func, select
from sqlalchemy.dialects.postgresql import insert as postgres_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.engine import make_url

from .models import utc_now

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_LOCK = int.from_bytes(b"FNschema", "big")
WRITE_LOCK = int.from_bytes(b"FNwrites", "big")


def open_database(path: Path, *, postgres_url: str | None = None):
    if postgres_url:
        url = make_url(postgres_url).set(drivername="postgresql+psycopg")
        engine = create_engine(url, pool_size=2, max_overflow=3, pool_pre_ping=True)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        engine = create_engine(URL.create("sqlite", database=str(path.resolve())))
        event.listen(engine, "connect", sqlite_settings)

    config = Config()
    config.set_main_option("script_location", str(ROOT / "migrations").replace("%", "%%"))
    with engine.begin() as connection:
        if postgres_url:
            connection.execute(select(func.pg_advisory_xact_lock(SCHEMA_LOCK)))
        config.attributes["connection"] = connection
        command.upgrade(config, "head")
    return engine


def sqlite_settings(connection, _):
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 5000")


def save_section(db, key, day, **changes):
    """Update only the submitted day or week section, preserving the other answers."""
    insert = postgres_insert if db.get_bind().dialect.name == "postgresql" else sqlite_insert
    statement = insert(key.class_).values({key: day, **changes})
    db.execute(
        statement.on_conflict_do_update(
            index_elements=[key], set_={**changes, "updated_at": utc_now()}
        )
    )
    db.commit()


def serialize_writes(db):
    connection = db.connection()
    if connection.dialect.name == "postgresql":
        connection.execute(select(func.pg_advisory_xact_lock(WRITE_LOCK)))
    else:
        connection.exec_driver_sql("BEGIN IMMEDIATE")
