import pytest
from fastapi.testclient import TestClient
from main import app
from database import SessionLocal, engine
import models

client = TestClient(app)

@pytest.fixture(scope="module")
def db():
    models.Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        models.Base.metadata.drop_all(bind=engine)

def test_register():
    response = client.post("/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "123456"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "testuser"
    assert data["email"] == "test@example.com"

def test_login():
    # регистрируем
    client.post("/register", json={
        "username": "testuser2",
        "email": "test2@example.com",
        "password": "secret"
    })
    response = client.post("/token", data={
        "username": "testuser2",
        "password": "secret"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_create_category():
    # регистрируем
    client.post("/register", json={
        "username": "catuser",
        "email": "cat@example.com",
        "password": "pass"
    })
    # получаем токен
    token = client.post("/token", data={"username": "catuser", "password": "pass"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    response = client.post("/categories", json={"name": "Тестовая категория"}, headers=headers)
    assert response.status_code == 200
    assert response.json()["name"] == "Тестовая категория"

def test_create_and_get_task():
    client.post("/register", json={
        "username": "taskuser",
        "email": "task@example.com",
        "password": "pass"
    })
    token = client.post("/token", data={"username": "taskuser", "password": "pass"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    task_data = {
        "title": "Тестовая задача",
        "importance": 5,
        "urgency": 3,
        "due_date": "2026-12-31T23:59:59"
    }
    response = client.post("/tasks", json=task_data, headers=headers)
    assert response.status_code == 200
    task_id = response.json()["id"]
    response = client.get(f"/tasks/{task_id}", headers=headers)
    assert response.status_code == 200
    assert response.json()["title"] == "Тестовая задача"

def test_recommend():
    client.post("/register", json={
        "username": "recuser",
        "email": "rec@example.com",
        "password": "pass"
    })
    token = client.post("/token", data={"username": "recuser", "password": "pass"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    # создаём две задачи
    client.post("/tasks", json={"title": "Низкий приоритет", "importance": 1, "urgency": 1}, headers=headers)
    client.post("/tasks", json={"title": "Высокий приоритет", "importance": 5, "urgency": 5}, headers=headers)
    response = client.get("/recommend", headers=headers)
    assert response.status_code == 200
    assert response.json()["title"] == "Высокий приоритет"