"""Health API tests (FR-015 and FR-042)."""

from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from task_api.db import get_session
from task_api.main import app


def test_health_returns_status_and_version(client):
    # TC-008
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok", "version": "v0.0.0-test"}


class BrokenSession(Session):
    def execute(self, *args, **kwargs):
        raise OperationalError("SELECT 1", {}, Exception("database is down"))


def test_health_fails_when_database_is_down(client):
    # The deploy job must fail when the backend cannot reach the database (TC-019).
    app.dependency_overrides[get_session] = lambda: BrokenSession()
    try:
        response = client.get("/api/health")
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 503
    assert response.json()["status"] == "error"
