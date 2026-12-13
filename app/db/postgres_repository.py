from app.models import Task, TaskStatus
from datetime import datetime, timezone,timedelta
from sqlalchemy import and_, or_
from sqlalchemy import select
from app.db.models import TaskRecord
from sqlalchemy.orm import Session
from sqlalchemy import select, func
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
        task_retrieved = self.db.get(TaskRecord, task_id)
        if task_retrieved is None:
            return None
        task_retrieved.status = new_status.value
        self.db.commit()
        self.db.refresh(task_retrieved)
        return to_domain_task(task_retrieved)

    def claim_next_task(self) -> Task | None:
        try:
            now = datetime.now(timezone.utc)
            statement = (
                select(TaskRecord)
                .where(
                    TaskRecord.status == TaskStatus.PENDING.value,
                    TaskRecord.attempt_count < TaskRecord.max_attempts,
                    or_(
                        TaskRecord.next_retry_at.is_(None),
                        TaskRecord.next_retry_at <= now,
                    ),
                )
                .order_by(TaskRecord.created_at,TaskRecord.task_id)
                .limit(1)
                .with_for_update(skip_locked=True)
            )

            record = self.db.scalars(statement).first()
            if record is None:
                self.db.rollback()
                return None

            record.status = TaskStatus.RUNNING.value
            record.attempt_count += 1
            record.next_retry_at = None
            self.db.commit()
            self.db.refresh(record)
            return to_domain_task(record)
        except Exception:
            self.db.rollback()
            raise

    def record_task_failure(
        self,
        task_id: UUID,
        error_message: str,
    ) -> Task | None:
        try:
            statement = (
            select(TaskRecord)
            .where(TaskRecord.task_id == task_id)
            .with_for_update()
        )

            task_retrieved = self.db.scalars(statement).one_or_none()
            if task_retrieved is None:
                return None
            if task_retrieved.status != TaskStatus.RUNNING.value:
                raise ValueError(
                    f"Cannot record failure for task in status {task_retrieved.status}"
                )
            if task_retrieved.attempt_count < task_retrieved.max_attempts:
                task_retrieved.status = TaskStatus.PENDING.value
                delay_seconds = 2 ** task_retrieved.attempt_count
                task_retrieved.next_retry_at = datetime.now(timezone.utc) + timedelta(
                    seconds=delay_seconds
                )
            else:
                task_retrieved.status = TaskStatus.FAILED.value
                task_retrieved.next_retry_at = None
            task_retrieved.last_error = error_message
            self.db.commit()
            self.db.refresh(task_retrieved)
            return to_domain_task(task_retrieved)
        except Exception:
            self.db.rollback()
            raise