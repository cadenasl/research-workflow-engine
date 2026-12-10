
from app.models import Task, TaskStatus

from sqlalchemy import select
from app.db.models import TaskRecord
from sqlalchemy.orm import Session
from sqlalchemy import select,func
from app.mappers import to_task_record, to_domain_task
from uuid import UUID


class PostgresTaskRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def save_task(self, task: Task) -> Task:
        
        task_record = to_task_record(task)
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
        task_retrieved=self.db.get(TaskRecord, task_id)
        if task_retrieved is None:
            return None
        task_retrieved.status=new_status.value
        self.db.commit()
        self.db.refresh(task_retrieved)
        return to_domain_task(task_retrieved)


    def claim_next_task(self) -> Task | None:
    
        statement = (
            select(TaskRecord)
            .where(TaskRecord.status == TaskStatus.PENDING.value)
            .order_by(TaskRecord.created_at)
            .limit(1)
            .with_for_update(skip_locked=True)
        )
    

   
        record = self.db.scalars(statement).first()
        if record is None:
            self.db.rollback()
            return None
    
        record.status=TaskStatus.RUNNING.value
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return to_domain_task(record)
   
    

