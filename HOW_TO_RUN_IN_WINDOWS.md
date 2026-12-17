# How to Run on Windows

This guide runs the task app on a Windows 10 or Windows 11 computer. Run every command in **PowerShell**. For the tests and the pipeline see [docs/how_to_run_and_test.md](docs/how_to_run_and_test.md).

The app has three parts: the web page (React, served by Nginx), the task API (FastAPI) and a PostgreSQL database.

## 1. Install the tools

| Tool | Needed for | Install command |
| --- | --- | --- |
| Git | Both ways | `winget install Git.Git` |
| Docker Desktop | Way A | `winget install Docker.DockerDesktop` |
| Python 3.12 | Way B | `winget install Python.Python.3.12` |
| uv | Way B | `winget install astral-sh.uv` |
| Node.js 24 | Way B | Download the Node.js 24 LTS installer from https://nodejs.org |

After the installs:

1. Close PowerShell and open it again, so it finds the new commands.
2. Open Docker Desktop once. If it asks to install or update WSL 2, accept and restart Windows. Wait until it shows **Engine running**.
3. Check the tools: `git --version`, `docker --version`, `uv --version`, `node -v` (v24).

Get the code:

```powershell
git clone <repository URL> cicd_sample_web_app
cd cicd_sample_web_app
```

## 2. Way A: run everything with Docker (recommended)

```powershell
Copy-Item .env.example .env
notepad .env
```

In `.env` set `POSTGRES_PASSWORD` to a password with letters and digits only. Save and close Notepad. Then:

```powershell
docker compose up -d --build --wait
```

Open http://localhost:8080. The footer shows `Version local`.

| Task | Command |
| --- | --- |
| See the containers | `docker compose ps` (all three show "healthy") |
| Read the logs | `docker compose logs -f backend` |
| Stop the app (keep the tasks) | `docker compose down` |
| Stop and delete the tasks | `docker compose down -v` |

If port 8080 is busy, set another port in `APP_PORT` in `.env`. Then run `docker compose up -d --wait` again.

## 3. Way B: run the parts without Docker

The API uses SQLite in `backend\tasks.db`. You do not need PostgreSQL. Use two PowerShell windows.

**Window 1: the API on http://localhost:8000**

```powershell
cd backend
uv sync
uv run uvicorn task_api.main:app --reload
```

**Window 2: the web page on http://localhost:5173**

```powershell
cd web
npm install
npm run dev
```

Open http://localhost:5173. The dev server sends `/api` to the API on port 8000.

Stop each part with `Ctrl+C`.

## 4. Run the checks

```powershell
cd backend
uv run pytest -q
uv run ruff check
cd ..\web
npm run lint
npm run build
```

## 5. Problems and fixes

| Problem | Fix |
| --- | --- |
| `npm : running scripts is disabled on this system` | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once. Then open PowerShell again. |
| `error during connect` or `docker daemon is not running` | Start Docker Desktop and wait for **Engine running**. |
| `Set POSTGRES_PASSWORD in .env` | The password in `.env` is empty. Fill it in. |
| A port is already in use | Find the program with `netstat -ano \| findstr :8080`. Stop it, or change `APP_PORT` in `.env`. |
| `uv` or `node` is not found | Close PowerShell and open it again after the install. |
