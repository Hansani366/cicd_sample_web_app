# Task API image. Build it from backend/ (FR-018).
FROM python:3.15-slim

# uv installs the locked packages. Pin its version on purpose (ISD-011).
COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /bin/uv

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Packages first so Docker can reuse this layer when only the code changes
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

COPY src ./src
RUN uv sync --locked --no-dev

# The pipeline passes the tag or the short commit hash (FR-016)
ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION} \
    PATH="/app/.venv/bin:$PATH"

# Do not run as root
RUN useradd --system --uid 10001 app
USER app

EXPOSE 8000
CMD ["uvicorn", "task_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
