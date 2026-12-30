from contextlib import asynccontextmanager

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
def list_tasks(db: Session = Depends(get_db)):
    return db.scalars(select(TaskRow).order_by(TaskRow.id)).all()


@app.post("/tasks", status_code=201, response_model=Task)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    task = TaskRow(title=payload.title)
    db.add(task)
    db.commit()
    return task