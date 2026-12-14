from pydantic import BaseModel
from pydantic import ConfigDict
from enum import Enum
from uuid import UUID
from datetime import datetime
from app.schemas import ProcessDatasetPayload
from zoneinfo import ZoneInfo

central_tz = ZoneInfo("America/Chicago")


class TaskStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class TaskType(str, Enum):
    PROCESS_DATASET = "process_dataset"


class Task(BaseModel):
    model_config = ConfigDict(extra="forbid")
    task_id: UUID
    task_type: TaskType
    payload: ProcessDatasetPayload
    status: TaskStatus
    created_at: datetime = datetime.now(central_tz)
    attempt_count: int = 0
    max_attempts: int = 3
    next_retry_at: datetime | None = None
    last_error: str | None = None
    lease_expires_at: datetime | None = None
    lease_owner: str | None = None
