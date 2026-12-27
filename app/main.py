from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Tasks API")


class TaskCreate(BaseModel):
    title: str


class Task(BaseModel):
    id: int
    title: str
    done: bool = False


tasks: list[Task] = []


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/tasks")
def list_tasks() -> list[Task]:
    return tasks


@app.post("/tasks", status_code=201)
def create_task(payload: TaskCreate) -> Task:
    task = Task(id=len(tasks) + 1, title=payload.title)
    tasks.append(task)
    return task