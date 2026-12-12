from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import insert
from sqlalchemy.exc import IntegrityError

from querygauge.db import initialize_database, make_engine
from querygauge.main import create_app
from querygauge.models import Comment, Ticket
from querygauge.seed import START
from querygauge.settings import Settings


def test_api_only_mode_requires_schema_without_inserting_demo_data(tmp_path):
    path = tmp_path / "service.sqlite3"
    engine = make_engine(path)
    try:
        with TestClient(create_app(engine, settings=Settings(demo=False, lab_enabled=False))) as client:
            assert client.get("/health/live").json() == {"status": "ok"}
            unavailable = client.get("/health/ready")
            assert unavailable.status_code == 503
            assert unavailable.json() == {"status": "unavailable"}

        initialize_database(engine)
        with engine.begin() as connection:
            connection.execute(insert(Ticket).values(id=700, subject="First import", created_at=START))

        with TestClient(create_app(engine, settings=Settings(demo=False, lab_enabled=False))) as client:
            assert client.get("/health/ready").json() == {"status": "ready"}
            assert client.get("/").status_code == 404
            assert client.get("/lab/benchmark").status_code == 404
            assert [
                (ticket["id"], ticket["subject"]) for ticket in client.get("/tickets").json()
            ] == [(700, "First import")]
    finally:
        engine.dispose()


def test_database_rejects_comments_for_missing_ticket(test_engine):
    initialize_database(test_engine)
    with pytest.raises(IntegrityError), test_engine.begin() as connection:
        connection.execute(
            insert(Comment).values(id=1, ticket_id=999, body="Orphan", created_at=START)
        )


def test_simultaneous_lab_requests_count_independently(tmp_path):
    settings = Settings(database_path=tmp_path / "demo.sqlite3")
    with TestClient(create_app(settings=settings)) as client, ThreadPoolExecutor() as pool:
        def run(offset):
            response = client.get("/lab/benchmark", params={"offset": offset})
            assert response.status_code == 200
            assert response.headers["cache-control"] == "no-store"
            data = response.json()
            return data["baseline_statements"], data["optimized_statements"]

        assert list(pool.map(run, [0, 50, 100] * 3)) == [(51, 2), (6, 2), (1, 1)] * 3


def test_api_only_environment_defaults_lab_to_disabled(monkeypatch, tmp_path):
    path = tmp_path / "configured.sqlite3"
    monkeypatch.setenv("QUERYGAUGE_DB_PATH", str(path))
    monkeypatch.setenv("QUERYGAUGE_DEMO", "false")
    monkeypatch.delenv("QUERYGAUGE_LAB", raising=False)
    assert Settings.from_env() == Settings(database_path=path, demo=False, lab_enabled=False)
