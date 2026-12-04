import os

# Use an in-memory SQLite database before the app module is imported.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["APP_VERSION"] = "v0.0.0-test"

import pytest
from fastapi.testclient import TestClient

from task_api.db import Base, engine
from task_api.main import app


@pytest.fixture()
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with TestClient(app) as test_client:
        yield test_client
