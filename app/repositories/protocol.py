
from typing import Protocol
from uuid import UUID

from app.models import Task


class TaskRepositoryProtocol(Protocol):

    def save_task(self, task: Task) -> Task:
        ...

    def get_task(self, task_id: UUID) -> Task | None:
        ...

    def list_all_tasks(self) -> list[Task]:
        ...
