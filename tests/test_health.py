from typing import Any

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

SECRET_TEXT = "unable to open database file at /secret/path"


class UnreachableSession:
    def execute(self, *args: Any, **kwargs: Any) -> None:
        raise OperationalError("SELECT 1", {}, Exception(SECRET_TEXT))

    def close(self) -> None:
        pass


def test_health_reports_status_version_and_database(client: TestClient, app: FastAPI) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": app.version, "database": "ok"}


def test_health_with_unreachable_database_is_a_503_problem(
    client: TestClient, app: FastAPI
) -> None:
    app.state.session_factory = UnreachableSession

    response = client.get("/health")

    assert response.status_code == 503
    assert response.headers["content-type"].startswith("application/problem+json")
    assert response.json()["code"] == "database_unavailable"


def test_health_problem_does_not_include_the_exception_text(
    client: TestClient, app: FastAPI
) -> None:
    app.state.session_factory = UnreachableSession

    response = client.get("/health")

    assert "secret" not in response.text
    assert "SELECT 1" not in response.text
