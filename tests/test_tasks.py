import pytest
from fastapi.testclient import TestClient

from app.main import app, tasks

client = TestClient(app)


@pytest.fixture(autouse=True)
def empty_tasks():
    tasks.clear()


def test_list_is_empty_at_start():
    response = client.get("/tasks")

    assert response.status_code == 200
    assert response.json() == []


def test_create_task():
    response = client.post("/tasks", json={"title": "Learn Docker"})

    assert response.status_code == 201
    assert response.json() == {"id": 1, "title": "Learn Docker", "done": False}


def test_created_task_is_in_the_list():
    client.post("/tasks", json={"title": "Learn Docker"})

    response = client.get("/tasks")

    assert len(response.json()) == 1


def test_title_is_required():
    response = client.post("/tasks", json={})

    assert response.status_code == 422