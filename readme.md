# Getting Started with CI/CD Pipelines (Sample Web App)

A Cybergate training project. It is a small task list app with a full GitLab CI/CD pipeline. The app is simple on purpose. The goal is the pipeline.

- **Frontend:** React with Vite. Nginx serves it and forwards `/api` to the backend.
- **Backend:** FastAPI with a REST API and pytest tests.
- **Database:** PostgreSQL 16 with a named volume.
- **Pipeline:** GitLab CI/CD with test and build and push and deploy stages. Images go to Docker Hub.

Requests go: browser → Nginx → FastAPI → PostgreSQL. Only Nginx has a host port.

The requirements are in [docs/requirements.md](docs/requirements.md) (SRS) and [docs/industry_scope.md](docs/industry_scope.md) (ISD). [docs/README.md](docs/README.md) lists every document.

## Run it on your laptop

You need Docker Desktop.

```bash
cp .env.example .env          # set POSTGRES_PASSWORD
docker compose up -d --build --wait
```

Open http://localhost:8080. To stop it use `docker compose down`. The tasks stay in the `db_data` volume.

[docs/how_to_run_and_test.md](docs/how_to_run_and_test.md) explains how to run each part without Docker and how to run the tests.

## Pipeline

```mermaid
flowchart LR
    A[git push] --> B[test<br/>pytest + Ruff<br/>ESLint + build]
    B --> C[build<br/>backend and web images]
    C --> D[push<br/>Docker Hub]
    D --> E{release tag?}
    E -- no --> F[stop]
    E -- yes --> G[deploy<br/>SSH + Docker Compose]
    G --> H[health check<br/>version = tag?]
```

| Stage | Job | When it runs | What it does |
| --- | --- | --- | --- |
| test | `test-backend` | Every push | `ruff check` and `ruff format --check`. Then the pytest tests. A failed test stops the pipeline. |
| test | `test-web` | Every push | ESLint. Then the TypeScript check and the Vite build. |
| build | `build-images` | Every push except Dependabot branches | Builds both images. Puts the version (tag or short commit hash) inside them. Keeps them in the project's GitLab Container Registry for the push job. |
| push | `push-images` | `main` and release tags | Pushes both images to Docker Hub with the short commit hash. A release also gets the tag name. |
| deploy | `deploy-test` | Release tags only | Copies the compose file to the server. Writes `.env`. Pulls the images and restarts the app. Then calls `/api/health` until it answers `ok` with the version of the tag. |

The test and build and deploy jobs skip the weekly Dependabot schedule. Build and push also skip branches that start with `dependabot`. So an update branch never reaches Docker Hub or the server.

### GitLab CI/CD variables

Add them in Settings > CI/CD > Variables. Mark every one as **protected**. Mark the secrets as **masked** too.

| Variable | Masked | Value |
| --- | --- | --- |
| `DOCKERHUB_USERNAME` | yes | The Docker Hub user or team name |
| `DOCKERHUB_TOKEN` | yes | A Docker Hub access token with read and write rights to the two repositories only. Never the account password. |
| `SSH_PRIVATE_KEY_B64` | yes | The deploy key on one line: `base64 < id_deploy \| tr -d '\n'`. Use a separate key for this app. |
| `SSH_KNOWN_HOSTS` | no | The output of `ssh-keyscan <server>`. The job checks the server key with it. |
| `DEPLOY_HOST` | no | The test server host name or IP |
| `DEPLOY_USER` | no | The SSH user. It must be able to run `docker` and write to `/opt/cicd-sample-app`. |
| `APP_PORT` | no | A free host port on the shared test server |
| `POSTGRES_PASSWORD` | yes | The database password on the server |

The build and push jobs also use the project's GitLab Container Registry. GitLab gives each job a login for it, so it needs no variable. Turn the registry on in Settings > General > Visibility if it is off.

Protect `main` and the tags `v*` in Settings > Repository. Then only the Tech Lead and the intern can push a release tag. In Settings > Merge requests turn on "Pipelines must succeed".

The Docker Hub repositories `cicd-sample-backend` and `cicd-sample-web` stay private until the Tech Lead checks that the images hold no secrets.

## Deploy a release

1. Merge the work into `main`.
2. Create a release tag with the Cybergate naming rule and push it:

   ```bash
   git tag -a v1.0.0-alpha.1 -m "v1.0.0-alpha.1"
   git push origin v1.0.0-alpha.1
   ```

3. The pipeline tests and builds and pushes the images. Then it deploys them.
4. The deploy job passes only when `/api/health` answers `ok` with `v1.0.0-alpha.1`.
5. Open the app. The footer shows `Version v1.0.0-alpha.1`.

The deploy job runs [deploy/remote_deploy.sh](deploy/remote_deploy.sh) on the server. It touches only this app's folder and images. It never runs `docker system prune` because other apps share the server.

## Roll back

1. Open Operate > Environments > test in GitLab.
2. Find the last working deployment and press **Rollback**.
3. GitLab runs the deploy job of that older tag again. The server pulls the older images from Docker Hub.
4. Check the footer version and `/api/health`.

## Pre-commit hooks and Dependabot

Set up the hooks once after you clone:

```bash
uvx pre-commit install
```

They check for secrets (gitleaks) and run Ruff and ESLint on each commit. Run `npm install` in `web/` first.

Dependabot runs on GitHub with [.github/dependabot.yml](.github/dependabot.yml). On GitLab it runs from a weekly pipeline schedule. See [.gitlab/dependabot-ci.yml](.gitlab/dependabot-ci.yml).
