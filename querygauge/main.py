from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from querygauge.benchmark import BenchmarkResponse, compare
from querygauge.db import make_engine
from querygauge.models import Base
from querygauge.schemas import TicketResponse
from querygauge.seed import seed_demo
from querygauge.tickets import fetch_optimized

STATIC = Path(__file__).with_name("static")

Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0, le=2**63 - 1)]


def create_app(engine: Engine | None = None) -> FastAPI:
    database = engine if engine is not None else make_engine(Path("querygauge.sqlite3"))

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        Base.metadata.create_all(database)
        with Session(database) as session:
            seed_demo(session)
        yield

    app = FastAPI(title="QueryGauge", lifespan=lifespan)

    @app.get("/tickets", response_model=list[TicketResponse])
    def get_tickets(limit: Limit = 50, offset: Offset = 0) -> list[TicketResponse]:
        with Session(database) as session:
            return fetch_optimized(session, limit, offset)

    @app.get("/lab/benchmark", response_model=BenchmarkResponse)
    def benchmark(limit: Limit = 50, offset: Offset = 0) -> BenchmarkResponse:
        with database.connect() as connection:
            return compare(connection, limit, offset)

    app.mount("/static", StaticFiles(directory=STATIC), name="static")

    @app.get("/", include_in_schema=False)
    def dashboard() -> FileResponse:
        return FileResponse(STATIC / "index.html")

    return app


app = create_app()
