import pytest
from fastapi.testclient import TestClient


@pytest.mark.parametrize(
    ("status", "expected_ids"),
    [
        ("active", ["CRD-2001", "CRD-2002", "CRD-2003", "CRD-2004"]),
        ("closed", ["CRD-2005"]),
    ],
)
def test_list_cards_by_status(client: TestClient, status: str, expected_ids: list[str]) -> None:
    all_cards = client.get("/cards").json()

    response = client.get("/cards", params={"status": status})

    assert response.status_code == 200
    assert [card["id"] for card in response.json()] == expected_ids
    assert response.json() == [card for card in all_cards if card["status"] == status]


def test_list_cards_without_status_returns_all_cards(client: TestClient) -> None:
    response = client.get("/cards")

    assert response.status_code == 200
    assert [card["id"] for card in response.json()] == [
        "CRD-2001",
        "CRD-2002",
        "CRD-2003",
        "CRD-2004",
        "CRD-2005",
    ]


def test_list_cards_reflects_a_card_closed_during_the_test(client: TestClient) -> None:
    closed = client.post("/cards/CRD-2002/close", headers={"X-Actor": "agent-31"})
    assert closed.status_code == 200

    active = client.get("/cards", params={"status": "active"})
    closed = client.get("/cards", params={"status": "closed"})

    assert active.status_code == 200
    assert [card["id"] for card in active.json()] == ["CRD-2001", "CRD-2003", "CRD-2004"]
    assert closed.status_code == 200
    assert [card["id"] for card in closed.json()] == ["CRD-2002", "CRD-2005"]


@pytest.mark.parametrize("status", ["unknown", "", "ACTIVE"])
def test_list_cards_with_invalid_status_is_a_400_problem(client: TestClient, status: str) -> None:
    response = client.get("/cards", params={"status": status})

    assert response.status_code == 400
    assert response.headers["content-type"].startswith("application/problem+json")
    assert response.json()["code"] == "validation_error"
