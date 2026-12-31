from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event
from sqlalchemy.orm import Session

from cards.repositories import authorizations as authorizations_repo
from tests.support import FrozenClock, authorization_body


@pytest.mark.parametrize(
    ("approved", "expected_indexes"),
    [("true", [0, 2]), ("false", [1, 3]), (None, [0, 1, 2, 3])],
)
def test_list_authorizations_by_decision(
    client: TestClient, clock: FrozenClock, approved: str | None, expected_indexes: list[int]
) -> None:
    decisions = []
    for category in ("5411", "7995", "5411", "7995"):
        response = client.post(
            "/cards/CRD-2001/authorizations",
            json=authorization_body(merchant_category=category),
        )
        assert response.status_code == 200
        decisions.append(response.json())
        clock.advance(timedelta(minutes=1))
    other = client.post("/cards/CRD-2002/authorizations", json=authorization_body())
    assert other.status_code == 200

    params = {} if approved is None else {"approved": approved}
    response = client.get("/cards/CRD-2001/authorizations", params=params)

    assert response.status_code == 200
    assert response.json() == [decisions[index] for index in expected_indexes]


@pytest.mark.parametrize("approved", ["invalid", ""])
def test_invalid_decision_is_a_400_problem(client: TestClient, approved: str) -> None:
    response = client.get("/cards/CRD-2001/authorizations", params={"approved": approved})

    assert response.status_code == 400
    assert response.headers["content-type"].startswith("application/problem+json")
    body = response.json()
    assert body["type"] == "https://problems.cards.example/validation-error"
    assert body["title"] == "Invalid request"
    assert body["status"] == 400
    assert body["detail"]
    assert body["code"] == "validation_error"


@pytest.mark.parametrize("approved", [None, "true", "false"])
def test_unknown_card_is_a_404(client: TestClient, approved: str | None) -> None:
    params = {} if approved is None else {"approved": approved}
    response = client.get("/cards/CRD-0000/authorizations", params=params)

    assert response.status_code == 404
    assert response.headers["content-type"].startswith("application/problem+json")


@pytest.mark.parametrize("approved", [True, False])
def test_repository_filters_in_query(session: Session, approved: bool) -> None:
    statements = []
    engine = session.get_bind()

    def record_statement(conn, cursor, statement, parameters, context, executemany):
        statements.append(statement)

    event.listen(engine, "before_cursor_execute", record_statement)
    try:
        authorizations_repo.list_for_card(session, "CRD-2001", approved=approved)
    finally:
        event.remove(engine, "before_cursor_execute", record_statement)

    assert len(statements) == 1
    assert "authorizations.approved" in statements[0].split("WHERE", 1)[1]
