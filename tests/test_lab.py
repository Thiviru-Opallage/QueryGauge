import pytest


@pytest.mark.parametrize(
    ("offset", "baseline", "optimized"), [(0, 51, 2), (50, 6, 2), (100, 1, 1)]
)
def test_lab_reports_measured_counts_and_api_response(client, offset, baseline, optimized):
    params = {"limit": 50, "offset": offset}
    response = client.get("/lab/benchmark", params=params)
    assert response.status_code == 200
    assert response.json() == {
        "baseline_statements": baseline,
        "optimized_statements": optimized,
        "budget": 3,
        "tickets": client.get("/tickets", params=params).json(),
    }


def test_lab_dashboard_and_assets_are_served(client):
    dashboard = client.get("/")
    assert dashboard.status_code == 200
    assert "Benchmark lab" in dashboard.text
    for path in ("lab.css", "lab.js", "mark.svg"):
        assert client.get(f"/static/{path}").status_code == 200
