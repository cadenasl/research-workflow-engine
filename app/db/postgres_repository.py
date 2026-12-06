
from app.models import Task, TaskStatus
from app.db.models import TaskRecord
from sqlalchemy.orm import Session
from sqlalchemy import select,func
from app.mappers import to_task_record, to_domain_task
from uuid import UUID


class PostgresTaskRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def save_task(self, task: Task) -> Task:
        # Convert Task into TaskRecord
        
        task_record = to_task_record(task)
        # Persist using SQLAlchemy
        # Return saved Task
        self.db.add(task_record)
        self.db.commit()
        self.db.refresh(task_record)
        return to_domain_task(task_record)

    def get_task(self, task_id: UUID) -> Task | None:
        task_record = self.db.get(TaskRecord, task_id)
        if task_record is None:
            return None
        return to_domain_task(task_record)

    def list_all_tasks(self) -> list[Task]:
        statement = select(TaskRecord)
        task_records = self.db.scalars(statement).all()

        return [to_domain_task(record) for record in task_records]
    def update_task_status(
    self,
    task_id: UUID,
    new_status: TaskStatus,
) -> Task | None:
    # 1. Retrieve the existing TaskRecord.
        task_retrieved=self.db.get(TaskRecord, task_id)
    # 2. If it doesn't exist, return None.
        if task_retrieved is None:
            return None
    # 3. Update its status.
        task_retrieved.status=new_status.value
    # 4. Commit the transaction.
        self.db.commit()

    # 5. Return the updated domain Task.
        self.db.refresh(task_retrieved)
        return to_domain_task(task_retrieved)

from sqlalchemy import select

def claim_next_task(self) -> Task | None:
    # 1. Find the oldest PENDING task.
    oldest_Task = self.db.scalars(
        select(TaskRecord)
        .where(TaskRecord.status == TaskStatus.PENDING.value)
        .order_by(TaskRecord.created_at)
        .limit(1)
        .with_for_update(skip_locked=True)
    ).first()
    return oldest_Task

    # 2. Lock it using FOR UPDATE SKIP LOCKED.

    # 3. If no task is available, return None.

    # 4. Change its status to RUNNING.

    # 5. Commit the transaction.

    # 6. Return the claimed domain Task.
    ...
    

