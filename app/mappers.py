from app.db.models import TaskRecord
from app.models import Task, TaskType, TaskStatus
from app.schemas import TaskResponse, ProcessDatasetPayload


def to_task_response(task: Task) -> TaskResponse:
    return TaskResponse(
        task_id=task.task_id,
        task_type=task.task_type.value,
        status=task.status.value,
        payload=task.payload,
        created_at=task.created_at,
    )


def to_task_record(task: Task) -> TaskRecord:
    return TaskRecord(
        task_id=task.task_id,
        task_type=task.task_type.value,
        status=task.status.value,
        payload=task.payload.model_dump(mode="json"),
        created_at=task.created_at,
        attempt_count=task.attempt_count,
        max_attempts=task.max_attempts,
        next_retry_at=task.next_retry_at,
        last_error=task.last_error,
        lease_expires_at=task.lease_expires_at,
        lease_owner=task.lease_owner,
    )


def to_domain_task(record: TaskRecord) -> Task:
    return Task(
        task_id=record.task_id,
        task_type=TaskType(record.task_type),  # Convert string to TaskType
        status=TaskStatus(record.status),  # Convert string to TaskStatus
        payload=ProcessDatasetPayload.model_validate(
            record.payload
        ),  # Convert dict to ProcessDatasetPayload
        created_at=record.created_at,
        attempt_count=record.attempt_count,
        max_attempts=record.max_attempts,
        next_retry_at=record.next_retry_at,
        last_error=record.last_error,
        lease_expires_at=record.lease_expires_at,
        lease_owner=record.lease_owner,
    )
