# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

The CI/CD training project of the internship (week 23). A small task list app (React + Vite, FastAPI, PostgreSQL behind Nginx) and a GitLab CI/CD pipeline that tests, builds, pushes to Docker Hub and deploys on a release tag. The pipeline is the point; keep the app to one page and one table (SRS section 3.6). It implements `docs/requirements.md` (SRS, IDs `FR-*`, `NFR-*`, `TC-*`). Read `docs/industry_scope.md` (ISD, IDs `ISD-*`) before you change anything: stop on a MUST NOT rule and ask before you add anything from its "Skip" group (login, HTTPS, Kubernetes). `docs/README.md` lists the known differences between the SRS and the code.

## Commands

```bash
# backend/ (Python 3.12, uv)
uv sync
uv run pytest -q                        # 11 tests on in-memory SQLite
uv run ruff check && uv run ruff format --check
uv run uvicorn task_api.main:app --reload

# web/ (Node 24)
npm install
npm run dev                             # :5173, proxies /api to :8000
npm run lint
npm run build                           # tsc + vite build

# whole app
cp .env.example .env                    # set POSTGRES_PASSWORD
docker compose up -d --build --wait     # http://localhost:8080
```

## Architecture

- `backend/src/task_api/`: `config.py` reads `DATABASE_URL` and `APP_VERSION` from the environment. `db.py` has the one `tasks` table (title max 200) and creates it at start; there is no Alembic. `main.py` has `GET/POST /api/tasks`, `PATCH/DELETE /api/tasks/{id}` and `GET /api/health`, which runs `SELECT 1` and returns `{"status","database","version"}` (503 when the database is down).
- `web/`: one page in `src/App.tsx`. The footer version comes from `VITE_APP_VERSION`, set at build time from the `APP_VERSION` build arg. `nginx.conf` serves the build, forwards `/api/` to `backend:8000` and falls back to `index.html`.
- `docker-compose.yml`: image names and tag come from `.env` (`BACKEND_IMAGE`, `WEB_IMAGE`, `APP_TAG`) so the server can run any version. Only `web` publishes a port. Health checks chain db → backend → web.
- `.gitlab-ci.yml`: `test-backend`, `test-web` → `build-images` (pushes both images to the project's GitLab Container Registry as `pipeline-$CI_PIPELINE_ID`; a `docker save` artifact is over GitLab's default 100 MB limit) → `push-images` (protected refs only, because the Docker Hub secrets are protected variables) → `deploy-test` (release tags matching `vX.Y.Z[-alpha|beta|pre-release.N]` only). The deploy job writes `.env` on the server through stdin, runs `deploy/remote_deploy.sh`, then polls `/api/health` until the version equals the tag. That version check is the week 23 fix: a plain "ok" once came from the old containers.

## Rules

- **The version must flow end to end.** `APP_VERSION` is the tag on a release and the short commit hash otherwise. The deploy health check compares it with `CI_COMMIT_TAG`. If you change the health response or how the version is set, keep that check working.
- Never print a secret in the pipeline: no `set -x`, no `echo` of a secret variable. Pass secrets through stdin (ISD-020).
- The test server is shared. Touch only `/opt/cicd-sample-app` and this app's images. Never `docker system prune` (ISD-023).
- Pin base image versions (ISD-011). Keep `.env` and `node_modules` out of images with the `.dockerignore` files.
- Build and push must skip Dependabot branches and the Dependabot schedule. Tests still run on Dependabot branches.
- One root `.gitignore`. Ask before every commit and push. Commit to `main`.
