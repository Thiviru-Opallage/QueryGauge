from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.engine import Engine

from querygauge.db import make_engine
from querygauge.main import create_app
from querygauge.settings import Settings


@pytest.fixture
def test_engine() -> Iterator[Engine]:
    engine = make_engine()
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def client(test_engine: Engine) -> Iterator[TestClient]:
    with TestClient(create_app(test_engine, settings=Settings())) as client:
        yield client
