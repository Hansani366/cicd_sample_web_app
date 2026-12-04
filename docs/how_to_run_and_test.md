# How to Run and Test

## 1. Run the full app with Docker Compose

You need only Docker Desktop (NFR-001 and NFR-012).

```bash
cp .env.example .env          # then set POSTGRES_PASSWORD
docker compose up -d --build --wait
```

Open http://localhost:8080. The footer shows `Version local`.

To stop the app use `docker compose down`. The tasks stay in the `db_data` volume. `docker compose down -v` also deletes the volume and the tasks.

## 2. Run the parts without Docker

Backend (Python 3.12 with uv):

```bash
cd backend
uv sync
uv run uvicorn task_api.main:app --reload     # http://localhost:8000. Uses SQLite in tasks.db.
uv run pytest -q                              # 11 tests
uv run ruff check && uv run ruff format --check
```

Web (Node 24):

```bash
cd web
npm install
npm run dev                                   # http://localhost:5173. Sends /api to localhost:8000.
npm run lint
npm run build
```

## 3. Automated tests

The pipeline runs these in the test stage. A failed test stops the pipeline (FR-033 and NFR-009).

| Test | Covers |
| --- | --- |
| `test_tasks.py::test_empty_list` | TC-007 (API part) |
| `test_tasks.py::test_add_task` and `test_edit_task` and `test_delete_task` | TC-005 (API part) |
| `test_tasks.py::test_mark_done_and_undone` | TC-006 (API part) |
| `test_tasks.py::test_title_is_required` and `test_title_max_200` | SRS 3.5 title rule |
| `test_tasks.py::test_missing_task_is_404` | Error handling |
| `test_tasks.py::test_done_tasks_go_last` | List order |
| `test_health.py::test_health_returns_status_and_version` | TC-008 and FR-015 |
| `test_health.py::test_health_fails_when_database_is_down` | TC-019 (the health check fails when the backend is broken) |

## 4. Manual test cases

| Test case | How to run it |
| --- | --- |
| TC-001 to TC-004 | Learning tasks in Docker Desktop. See SRS section 3.9.1. |
| TC-005 to TC-007 | Use the page in the browser. Reload after each step. |
| TC-009 | `docker compose up -d --build --wait` on a laptop with only Docker Desktop. All three containers show "healthy". |
| TC-010 | `docker compose stop db backend` then `docker compose up -d`. The backend waits for the database health check. |
| TC-011 | Add tasks. `docker compose down` then `docker compose up -d`. The tasks are still there. |
| TC-012 | `docker ps`. Only the web container shows a host port. |
| TC-013 | `docker image ls` (web image under 100 MB). `docker run --rm --entrypoint ls <image> -a /app` shows no `.env` and no `node_modules`. |
| TC-014 | Open `/api/tasks` and `/` and `/any/page`. The last one loads the page (Nginx sends `index.html`). |
| TC-015 to TC-018 | Push to GitLab and read the pipeline. See the README section "Pipeline". |
| TC-016 | Change an assert in `backend/tests/test_tasks.py` so it fails. Push. The pipeline stops at `test-backend`. No new tag appears in Docker Hub. |
| TC-019 | Push a release tag with a broken backend. The deploy job fails at the health check. |
| TC-020 | Operate > Environments > test > Rollback on the last working deployment. |
| TC-021 to TC-023 | Read the job logs. Run `uvx pre-commit run gitleaks --all-files`. Check Settings > CI/CD > Variables. |
| TC-025 | `docker image ls` on the server after two releases. Only the current tag of each image is left. |
| TC-028 | Browser developer tools at 360px wide. No side scrolling. |
