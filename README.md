# QueryGauge

QueryGauge is a Python 3.12 benchmark for a fictional help-desk API. It demonstrates the N+1 query problem with SQL statement counts and checks that batching preserves the JSON response.

## Run the lab

```sh
python -m venv .venv
# PowerShell: .\.venv\Scripts\Activate.ps1
# macOS or Linux: source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m uvicorn querygauge.main:app
```

Open the [benchmark lab](http://127.0.0.1:8000/) to compare the two strategies, inspect tickets, and open the raw JSON for the current page. The [OpenAPI reference](http://127.0.0.1:8000/docs) documents the API. Startup seeds 55 tickets into an empty SQLite database.

`GET /tickets?limit=50&offset=0` returns a JSON array. Each ticket has `id`, `subject`, `created_at`, and `latest_comment`, which is `null` for tickets without comments. `limit` accepts 1–100 and `offset` accepts a nonnegative integer. Both ticket order and comment selection use descending timestamps followed by descending IDs.

## Test the API

```sh
python -m pytest -q
```

The suite uses FastAPI’s [TestClient](https://fastapi.tiangolo.com/tutorial/testing/) with an isolated SQLite engine. The query-budget tests attach [`before_cursor_execute`](https://docs.sqlalchemy.org/en/20/core/events.html#sqlalchemy.events.ConnectionEvents.before_cursor_execute) after startup and count statements during the request. GitHub Actions runs the suite on Python 3.12. The tests require neither Docker nor a running server.

| Offset at limit 50 | Ticket IDs | Baseline statements | Optimized statements | Budget |
| --- | --- | ---: | ---: | ---: |
| 0 | 55–6 | 51 | 2 | 3 |
| 50 | 5–1 | 6 | 2 | 3 |
| 100 | Empty | 1 | 1 | 1 |

The optimized path fetches the ticket page first. A second query uses `row_number()` to rank comments for those ticket IDs and returns the top-ranked comment per ticket. The empty page skips the comment query.

To reproduce the baseline failures in an isolated checkout, run the following from the repository root and run the two test commands from the new checkout after installing the development dependencies.

```sh
git worktree add --detach ../QueryGauge-baseline baseline-n-plus-one
cd ../QueryGauge-baseline
python -m pytest -q tests/test_tickets_response.py
python -m pytest -q tests/test_query_budget.py
```

The baseline response tests pass, and the budget tests fail for offsets 0 and 50. The dashboard’s comparison endpoint independently measures both strategies on the same requested page.
