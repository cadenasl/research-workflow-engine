from app.models import Task, TaskStatus
from datetime import datetime, timezone,timedelta
from sqlalchemy import and_, or_
from sqlalchemy import select
from app.db.models import TaskRecord
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from app.mappers import to_task_record, to_domain_task
from uuid import UUID, uuid4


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
        lease_owner: str
    ) -> Task | None:
        try:
            
            statement = (
                            select(TaskRecord)
                            .where(
                                TaskRecord.task_id == task_id,
                            )
                            .with_for_update()
                        )
            task_retrieved = self.db.scalars(statement).one_or_none()
            now = datetime.now(timezone.utc)
            if task_retrieved is None:
                self.db.rollback()
                return None
            if task_retrieved.lease_owner != lease_owner:
                raise ValueError("Task lease ownership mismatch")
            if task_retrieved.lease_expires_at is None:
                raise ValueError("Task lease has expired")
            if task_retrieved.lease_expires_at<=now:
                raise ValueError("Task lease is not longer valid")
            if task_retrieved.status != TaskStatus.RUNNING.value:
                raise ValueError(
                f"Cannot complete task in status {task_retrieved.status}"
                )
            if new_status != TaskStatus.COMPLETED:
                raise ValueError("Only COMPLETED status is supported")
            task_retrieved.status = new_status.value
            
            task_retrieved.lease_owner = None
            task_retrieved.lease_expires_at = None
            self.db.commit()
            self.db.refresh(task_retrieved)
            return to_domain_task(task_retrieved)
        except Exception:
            self.db.rollback()
            raise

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
            record.lease_expires_at = now + timedelta(seconds=30)
            record.lease_owner = str(uuid4())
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
        lease_owner: str,
    ) -> Task | None:
        try:
            statement = (
            select(TaskRecord)
            .where(TaskRecord.task_id == task_id)
            .with_for_update()
        )

            task_retrieved = self.db.scalars(statement).one_or_none()
            if task_retrieved is None:
                self.db.rollback()
                return None
            if task_retrieved.status != TaskStatus.RUNNING.value:
                raise ValueError(
                    f"Cannot record failure for task in status {task_retrieved.status}"
                )
            if task_retrieved.lease_owner != lease_owner:
                raise ValueError(
                    f"Cannot record failure for task not owned by lease owner {lease_owner}"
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
            task_retrieved.lease_owner = None
            task_retrieved.lease_expires_at = None
            self.db.commit()
            self.db.refresh(task_retrieved)
            return to_domain_task(task_retrieved)
        except Exception:
            self.db.rollback()
            raise
    def recover_expired_tasks(self) -> int:
        try:
            now = datetime.now(timezone.utc)

            statement = (
                select(TaskRecord)
                .where(
                    TaskRecord.status == TaskStatus.RUNNING.value,
                    TaskRecord.lease_expires_at <= now,
                )
                .with_for_update(skip_locked=True)
            )

            expired_tasks = self.db.scalars(statement).all()
            count = 0
            for task in expired_tasks:
                if task.attempt_count < task.max_attempts:
                    task.status = TaskStatus.PENDING.value
                    task.next_retry_at = now
                else:
                    task.status = TaskStatus.FAILED.value
                    task.next_retry_at = None
                task.last_error = "Worker lease expired"
                task.lease_owner = None
                task.lease_expires_at = None
                count += 1
            self.db.commit()
            return count
        except Exception:
            self.db.rollback()
            raise