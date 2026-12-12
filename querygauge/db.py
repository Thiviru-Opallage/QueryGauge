from pathlib import Path

from sqlalchemy import URL, create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.pool import StaticPool


def make_engine(path: Path | None = None) -> Engine:
    database = str(path) if path is not None else ":memory:"
    options = {"poolclass": StaticPool} if path is None else {}
    return create_engine(
        URL.create("sqlite", database=database),
        connect_args={"check_same_thread": False},
        **options,
    )
