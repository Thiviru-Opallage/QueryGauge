import pytest


def test_first_page_response(client):
    response = client.get("/tickets", params={"limit": 50, "offset": 0})
    assert response.status_code == 200
    tickets = response.json()
    assert [ticket["id"] for ticket in tickets] == list(range(55, 5, -1))
    assert tickets[0] == {
        "id": 55,
        "subject": "Password reset link expired",
        "created_at": "2025-03-08T09:27:00",
        "latest_comment": {
            "id": 551,
            "ticket_id": 55,
            "body": "Confirmed the new link works. Closing this ticket.",
            "created_at": "2025-03-08T09:28:00",
        },
    }
    assert tickets[1]["latest_comment"] == {
        "id": 541,
        "ticket_id": 54,
        "body": "Customer confirmed the regenerated export includes all rows.",
        "created_at": "2025-03-08T09:27:00",
    }
    assert tickets[1]["created_at"] == tickets[2]["created_at"]
    assert tickets[2]["latest_comment"] is None


def test_second_page_response(client):
    response = client.get("/tickets", params={"limit": 50, "offset": 50})
    assert response.status_code == 200
    tickets = response.json()
    assert [ticket["id"] for ticket in tickets] == [5, 4, 3, 2, 1]
    assert tickets[0]["latest_comment"] == {
        "id": 51,
        "ticket_id": 5,
        "body": "Support verified the archived report is available.",
        "created_at": "2025-03-08T09:03:00",
    }
    assert tickets[1]["latest_comment"] is None


def test_third_page_response(client):
    response = client.get("/tickets", params={"limit": 50, "offset": 100})
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize("params", [{"limit": 0}, {"limit": 101}, {"offset": -1}, {"offset": 2**63}])
def test_pagination_validation(client, params):
    assert client.get("/tickets", params=params).status_code == 422
