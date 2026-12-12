from pathlib import Path

from sqlalchemy import URL, create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from querygauge.models import Base
from querygauge.seed import seed_demo


def make_engine(path: Path | None = None) -> Engine:
    database = str(path) if path is not None else ":memory:"
    options = {"poolclass": StaticPool} if path is None else {}
    engine = create_engine(
        URL.create("sqlite", database=database),
        connect_args={"check_same_thread": False, "autocommit": False},
        **options,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _):
        # SQLite ignores this PRAGMA inside a transaction.
        connection.autocommit = True
        try:
            connection.execute("PRAGMA foreign_keys=ON").close()
        finally:
            connection.autocommit = False

    return engine


def initialize_database(engine: Engine, *, demo: bool = False) -> None:
    with engine.begin() as connection:
        Base.metadata.create_all(connection)
        if demo:
            with Session(connection) as session, session.begin():
                seed_demo(session)
