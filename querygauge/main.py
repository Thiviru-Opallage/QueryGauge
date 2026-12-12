import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, Query, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from querygauge.benchmark import BenchmarkResponse, compare
from querygauge.db import initialize_database, make_engine
from querygauge.models import Comment, Ticket
from querygauge.schemas import TicketResponse
from querygauge.settings import Settings
from querygauge.tickets import fetch_optimized

STATIC = Path(__file__).with_name("static")
logger = logging.getLogger("uvicorn.error")
Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0, le=2**63 - 1)]


def create_app(engine: Engine | None = None, *, settings: Settings | None = None) -> FastAPI:
    config = settings if settings is not None else Settings.from_env()
    database = engine if engine is not None else make_engine(config.database_path)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        try:
            if config.demo:
                initialize_database(database, demo=True)
            yield
        finally:
            if engine is None:
                database.dispose()

    app = FastAPI(title="QueryGauge", version="1.0.0", lifespan=lifespan)

    @app.get("/health/live")
    def liveness() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/health/ready", responses={503: {"description": "Database unavailable"}})
    def readiness(response: Response) -> dict[str, Literal["ready", "unavailable"]]:
        try:
            with database.connect() as connection:
                connection.execute(select(Ticket).limit(0)).close()
                connection.execute(select(Comment).limit(0)).close()
        except SQLAlchemyError as error:
            logger.warning("Database readiness check failed (%s)", type(error).__name__)
            response.status_code = 503
            return {"status": "unavailable"}
        return {"status": "ready"}

    @app.get("/tickets", response_model=list[TicketResponse])
    def get_tickets(limit: Limit = 50, offset: Offset = 0) -> list[TicketResponse]:
        with Session(database) as session:
            return fetch_optimized(session, limit, offset)

    if config.lab_enabled:
        @app.get("/lab/benchmark", response_model=BenchmarkResponse)
        def benchmark(response: Response, limit: Limit = 50, offset: Offset = 0) -> BenchmarkResponse:
            response.headers["Cache-Control"] = "no-store"
            with database.begin() as connection:
                return compare(connection, limit, offset)

        app.mount("/static", StaticFiles(directory=STATIC), name="static")

        @app.get("/", include_in_schema=False)
        def dashboard() -> FileResponse:
            return FileResponse(STATIC / "index.html")

    return app


app = create_app()
