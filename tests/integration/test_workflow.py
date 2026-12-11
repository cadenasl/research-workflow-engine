import pytest
from fastapi.testclient import TestClient
from app.models import TaskStatus
from app.workers.task_worker import process_one_task
from sqlalchemy import  delete
from app.main import app
from app.db.models import TaskRecord
from app.dependencies import get_db


@pytest.fixture
def client(session_factory):

    def override_get_db():
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)
        
def test_task_completes_workflow(client, session_factory):
    # 1. POST /tasks through TestClient.
    response = client.post("/tasks", json={
            "task_type": "process_dataset",
            "payload": {
                "dataset_id": "ds-123",
                "operation": "validate"
            }
        })
    # 2. Verify the response is 201 and PENDING.
    assert response.status_code == 201
    data = response.json()
    assert data is not None
    assert data["status"] == TaskStatus.PENDING.value
    task_id = data["task_id"]

    try:
        # 3. Run process_one_task() with the test session factory.
        result = process_one_task(session_factory=session_factory)
        assert result is True

        # 4. GET /tasks/{task_id} through TestClient.
        response = client.get(f"/tasks/{task_id}")

        # 5. Verify the task is COMPLETED.
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == TaskStatus.COMPLETED.value
    finally:
        # 6. Clean up the inserted task.
        with session_factory() as session:
            session.execute(
                delete(TaskRecord).where(
                    TaskRecord.task_id == task_id
                )
            )
            session.commit()