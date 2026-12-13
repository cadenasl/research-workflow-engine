from datetime import timezone,datetime,timedelta
from app.db.postgres_repository import PostgresTaskRepository
from app.db.models import TaskRecord
from app.models import TaskStatus


def test_task_retries(session_factory, sample_task):
    try:
      with session_factory() as session:
        repo = PostgresTaskRepository(session)  
        saved_task = repo.save_task(sample_task)
        assert saved_task is not None
      with session_factory() as session:
        repo = PostgresTaskRepository(session)  
        claimed_task = repo.claim_next_task()
        assert claimed_task is not None
        assert claimed_task.task_id == sample_task.task_id
        assert claimed_task.status == TaskStatus.RUNNING
        assert claimed_task.attempt_count == 1
      before_failure = datetime.now(timezone.utc)
      with session_factory() as session:
        repo = PostgresTaskRepository(session)  
        failed_task = repo.record_task_failure(claimed_task.task_id, "temporary timeout")
        after_failure = datetime.now(timezone.utc)
        assert failed_task is not None
        assert failed_task.status == TaskStatus.PENDING
        assert failed_task.last_error == "temporary timeout"
        assert failed_task.attempt_count == 1
        assert failed_task.next_retry_at is not None
        assert failed_task.next_retry_at>= before_failure + timedelta(seconds=2)
        assert failed_task.next_retry_at <= after_failure + timedelta(seconds=2)
        # This is a placeholder for the actual test implementation
      with session_factory() as session:
            repo = PostgresTaskRepository(session)  
            retried_task = repo.claim_next_task()
            assert retried_task is None
    finally:
        with session_factory() as session:
            record = session.get(TaskRecord, sample_task.task_id)

            if record is not None:
                session.delete(record)
                session.commit()