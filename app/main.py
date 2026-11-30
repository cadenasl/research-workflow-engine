from typing import Annotated
from uuid import UUID
from fastapi import HTTPException
from fastapi import Depends, FastAPI, status
from app.services.task_service import TaskService
from app.schemas import TaskCreate, TaskResponse
from app.dependencies import get_task_service
from app.mappers import to_task_response

app = FastAPI(
    title="Research Workflow Engine",
    version="0.1.0",
)
task_service=Annotated[TaskService, Depends(get_task_service)]

@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "healthy"}

@app.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    request: TaskCreate,
    service: task_service
) -> TaskResponse:
    # Call the service to create a task
    # Return the saved task
    task = service.create_task(request)
    return to_task_response(task)
@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: UUID,
    service: task_service,
) -> TaskResponse:
    # Retrieve task
    task=service.get_task(task_id)
    if task is None:
        raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Task not found",
        )
    return to_task_response(task)
@app.get("/tasks", response_model=list[TaskResponse])
def list_tasks(
    service: task_service,
) -> list[TaskResponse]:
    tasks = service.list_tasks()
    responseList=[]
    for task in tasks:
        responseList.append(
            to_task_response(task)
        )
    return responseList


   
   