"""Task API (FR-010 to FR-015)."""

from contextlib import asynccontextmanager
from datetime import datetime
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Response, status
from pydantic import BaseModel, ConfigDict, StringConstraints
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from task_api import config
from task_api.db import TITLE_MAX, Task, get_session, init_db

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=TITLE_MAX)]
DbSession = Annotated[Session, Depends(get_session)]


class TaskCreate(BaseModel):
    title: Title


class TaskUpdate(BaseModel):
    title: Title | None = None
    is_done: bool | None = None


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    is_done: bool
    created_at: datetime
    updated_at: datetime


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(title="CI/CD sample task API", version=config.APP_VERSION, lifespan=lifespan)


@app.get("/api/health")
def health(session: DbSession, response: Response) -> dict:
    """Status and version (FR-015). The deploy job compares the version with the tag (FR-042)."""
    try:
        session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "error", "database": "down", "version": config.APP_VERSION}
    return {"status": "ok", "database": "ok", "version": config.APP_VERSION}


@app.get("/api/tasks")
def list_tasks(session: DbSession) -> list[TaskOut]:
    tasks = session.scalars(select(Task).order_by(Task.is_done, Task.created_at.desc(), Task.id))
    return [TaskOut.model_validate(t) for t in tasks]


@app.post("/api/tasks", status_code=status.HTTP_201_CREATED)
def create_task(body: TaskCreate, session: DbSession) -> TaskOut:
    task = Task(title=body.title)
    session.add(task)
    session.commit()
    return TaskOut.model_validate(task)


def _get_task(session: Session, task_id: int) -> Task:
    task = session.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.patch("/api/tasks/{task_id}")
def update_task(task_id: int, body: TaskUpdate, session: DbSession) -> TaskOut:
    task = _get_task(session, task_id)
    if body.title is not None:
        task.title = body.title
    if body.is_done is not None:
        task.is_done = body.is_done
    session.commit()
    return TaskOut.model_validate(task)


@app.delete("/api/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, session: DbSession) -> None:
    session.delete(_get_task(session, task_id))
    session.commit()
