from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import Base, TaskRow, engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Tasks API", lifespan=lifespan)
DbSession = Annotated[Session, Depends(get_db)]


class TaskCreate(BaseModel):
    title: str


class Task(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    done: bool


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/tasks", response_model=list[Task])
def list_tasks(db: DbSession):
    return db.scalars(select(TaskRow).order_by(TaskRow.id)).all()


@app.post("/tasks", status_code=201, response_model=Task)
def create_task(payload: TaskCreate, db: DbSession):
    task = TaskRow(title=payload.title)
    db.add(task)
    db.commit()
    return task