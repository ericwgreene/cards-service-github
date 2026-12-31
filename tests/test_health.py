from typing import Any
from unittest.mock import Mock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from cards.api import errors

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


def test_health_database_failure_uses_centralized_error_handler(
    client: TestClient, app: FastAPI, monkeypatch: pytest.MonkeyPatch
) -> None:
    app.state.session_factory = UnreachableSession
    problem_response = Mock(wraps=errors.problem_response)
    monkeypatch.setattr(errors, "problem_response", problem_response)

    response = client.get("/health")

    assert response.status_code == 503
    problem_response.assert_called_once_with(
        status=503,
        code="database_unavailable",
        title="Database unavailable",
        detail="The database could not be reached.",
    )
