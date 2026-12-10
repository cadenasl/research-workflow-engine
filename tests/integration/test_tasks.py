
from time import strptime
from urllib import response

from fastapi.testclient import TestClient
import pytest
from uuid import UUID, uuid4
from app.main import app
from app.models import TaskStatus, TaskType
import datetime as dt
from app.services.task_service import TaskService
from app.taskRepository import TaskRepository
from app.dependencies import get_task_service

pytestmark = pytest.mark.integration


@pytest.fixture
def client():
    repository = TaskRepository()
    service = TaskService(repository)

    app.dependency_overrides[get_task_service] = lambda: service

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.pop(get_task_service, None)




def test_create_task_returns_201(client: TestClient):
    response = client.post(
        "/tasks",
        json={
            "task_type": "process_dataset",
            "payload": {
                "dataset_id": "ds-123",
                "operation": "validate"
            }
        }
    )
    data = response.json()
    # Add your assertions here.
    assert response.status_code == 201
    assert isinstance(UUID(data["task_id"]), UUID)
    assert data["status"] == TaskStatus.PENDING.value
    assert data["task_type"] == TaskType.PROCESS_DATASET.value
    assert data["payload"] == {
        "dataset_id": "ds-123",
        "operation": "validate"
    }
    assert "created_at" in data
    assert data["created_at"] is not None
    created_at = dt.datetime.fromisoformat(data["created_at"])
    assert created_at.utcoffset() == dt.timedelta(0)
    
def test_get_existing_task(client: TestClient):
    # 1. Create a task using POST /tasks
    create_response = client.post(
        "/tasks",
        json={
            "task_type": "process_dataset",
            "payload": {
                "dataset_id": "ds-123",
                "operation": "validate"
            }
        }
    )

    # 2. Verify creation returned HTTP 201
    assert create_response.status_code == 201
    create_data = create_response.json()

    # 3. Extract task_id from the response
    task_id = create_data["task_id"]

    # 4. Retrieve the task using GET /tasks/{task_id}
    get_response = client.get(f"/tasks/{task_id}")
    # 5. Verify GET returned HTTP 200
    assert get_response.status_code == 200
    # 6. Verify the retrieved task matches
    get_data = get_response.json()
    assert get_data["task_id"] == create_data["task_id"]
    assert get_data["status"] == create_data["status"]
    assert get_data["task_type"] == create_data["task_type"]
    assert get_data["payload"] == create_data["payload"]
    assert get_data["created_at"] == create_data["created_at"]

def test_get_nonexistent_task_returns_404(client: TestClient):
    task_id = uuid4()

    # 1. Send GET /tasks/{task_id}
    get_response = client.get(f"/tasks/{task_id}")
    # 2. Verify HTTP 404
    assert get_response.status_code == 404

    # 3. Verify the response contains:
    #    {"detail": "Task not found"}
    assert get_response.json() == {"detail": "Task not found"}
def test_list_tasks_empty(client: TestClient):
    response = client.get("/tasks")

    # Verify HTTP 200
    assert response.status_code == 200
    # Verify response is an empty list
    assert response.json() == []
def test_list_multiple_tasks(client: TestClient):
    # Create two tasks using POST /tasks
    response = client.post(
            "/tasks",
            json={
                "task_type": "process_dataset",
                "payload": {
                    "dataset_id": "ds-123",
                    "operation": "validate"
                }
            }
        )
    response2 = client.post(
            "/tasks",
            json={
                "task_type": "process_dataset",
                "payload": {
                    "dataset_id": "ds-456",
                    "operation": "validate"
                }
            }
        )
    assert response.status_code == 201
    assert response2.status_code == 201
    # Use different dataset IDs

    # Retrieve all tasks using GET /tasks
    list_response = client.get("/tasks")

    # Verify HTTP 200
    assert list_response.status_code == 200
    # Verify exactly two tasks are returned
    list_data = list_response.json()
    assert len(list_data) == 2
    # Verify their task IDs match the created tasks
    task_ids = {create_data["task_id"] for create_data in [response.json(), response2.json()]}
    returned_task_ids = {task["task_id"] for task in list_data}
    assert task_ids == returned_task_ids
    dataset_ids = {
    task["payload"]["dataset_id"]
    for task in list_data
    }

    assert dataset_ids == {"ds-123", "ds-456"}