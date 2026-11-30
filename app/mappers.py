from app.models import Task
from app.schemas import TaskResponse

def to_task_response(task: Task) -> TaskResponse:
    return TaskResponse(
        task_id=task.task_id,
        task_type=task.task_type.value,
        status=task.status.value,
        payload=task.payload,
        created_at=task.created_at,
    )