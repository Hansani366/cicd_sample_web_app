"""Settings. Each one comes from an environment variable (FR-025)."""

import os

# PostgreSQL in Docker Compose. Tests use SQLite.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tasks.db")

# The Git tag on a release or the short commit hash. The pipeline sets it
# as a build argument (FR-016). The deploy job compares it with the tag (FR-042).
APP_VERSION = os.getenv("APP_VERSION", "dev")
