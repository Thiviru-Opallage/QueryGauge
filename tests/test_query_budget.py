import pytest
from sqlalchemy import event


@pytest.mark.parametrize(("offset", "size", "budget"), [(0, 50, 3), (50, 5, 3), (100, 0, 1)])
def test_ticket_page_stays_within_query_budget(client, test_engine, offset, size, budget):
    statements = []

    def count_statement(conn, cursor, statement, parameters, context, executemany):
        statements.append(statement)

    # The client fixture starts the app and seeds the database before this listener is attached.
    event.listen(test_engine, "before_cursor_execute", count_statement)
    try:
        response = client.get("/tickets", params={"limit": 50, "offset": offset})
    finally:
        event.remove(test_engine, "before_cursor_execute", count_statement)

    assert response.status_code == 200
    assert len(response.json()) == size
    assert len(statements) <= budget, f"Offset {offset}: {len(statements)} statements (budget {budget})"
