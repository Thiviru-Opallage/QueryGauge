from collections.abc import Callable

from pydantic import BaseModel
from sqlalchemy import event
from sqlalchemy.engine import Connection
from sqlalchemy.orm import Session

from querygauge.schemas import TicketResponse
from querygauge.tickets import fetch_baseline, fetch_optimized

STATEMENT_BUDGET = 3
TicketFetcher = Callable[[Session, int, int], list[TicketResponse]]


class BenchmarkResponse(BaseModel):
    baseline_statements: int
    optimized_statements: int
    budget: int
    tickets: list[TicketResponse]


def measure(
    connection: Connection, fetch: TicketFetcher, limit: int, offset: int
) -> tuple[int, list[TicketResponse]]:
    count = 0

    def count_statement(conn, cursor, statement, parameters, context, executemany):
        nonlocal count
        count += 1

    # A connection-local listener keeps simultaneous benchmark runs independent.
    event.listen(connection, "before_cursor_execute", count_statement)
    try:
        with Session(connection) as session:
            tickets = fetch(session, limit, offset)
    finally:
        event.remove(connection, "before_cursor_execute", count_statement)
    return count, tickets


def compare(connection: Connection, limit: int, offset: int) -> BenchmarkResponse:
    baseline, _ = measure(connection, fetch_baseline, limit, offset)
    optimized, tickets = measure(connection, fetch_optimized, limit, offset)
    return BenchmarkResponse(
        baseline_statements=baseline,
        optimized_statements=optimized,
        budget=STATEMENT_BUDGET,
        tickets=tickets,
    )
