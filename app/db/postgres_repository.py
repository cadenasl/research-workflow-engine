
from app.models import Task, TaskStatus
from app.db.models import TaskRecord
from sqlalchemy.orm import Session
from sqlalchemy import select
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
    
