import pytest
from sqlalchemy import select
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
        assert isinstance(claimed_task.lease_owner, str)
        assert claimed_task.lease_owner
      before_failure = datetime.now(timezone.utc)
      with session_factory() as session:
        repo = PostgresTaskRepository(session) 
         
        failed_task = repo.record_task_failure(claimed_task.task_id, "temporary timeout",claimed_task.lease_owner)
        after_failure = datetime.now(timezone.utc)
        assert failed_task is not None
        assert failed_task.status == TaskStatus.PENDING
        assert failed_task.last_error == "temporary timeout"
        assert failed_task.attempt_count == 1
        assert failed_task.next_retry_at is not None
        assert failed_task.next_retry_at>= before_failure + timedelta(seconds=2)
        assert failed_task.next_retry_at <= after_failure + timedelta(seconds=2)
        assert failed_task.lease_owner is None
        assert failed_task.lease_expires_at is None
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
def test_task_fails_after_max_attempts(session_factory, sample_task):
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
          assert isinstance(claimed_task.lease_owner, str)
          assert claimed_task.lease_owner
          first_lease_owner = claimed_task.lease_owner
        before_failure = datetime.now(timezone.utc)
        with session_factory() as session:
          repo = PostgresTaskRepository(session)  
          failed_task = repo.record_task_failure(claimed_task.task_id, "temporary timeout",claimed_task.lease_owner)
          after_failure = datetime.now(timezone.utc)
          assert failed_task is not None
          assert failed_task.status == TaskStatus.PENDING
          assert failed_task.last_error == "temporary timeout"
          assert failed_task.attempt_count == 1
          assert failed_task.next_retry_at is not None
          assert failed_task.lease_owner is None
          assert failed_task.lease_expires_at is None
          assert failed_task.next_retry_at>= before_failure + timedelta(seconds=2)
          assert failed_task.next_retry_at <= after_failure + timedelta(seconds=2)
         
        with session_factory() as session:
          record = session.get(TaskRecord, sample_task.task_id)
          record.next_retry_at = datetime.now(timezone.utc) - timedelta(seconds=1)
          session.commit()
        with session_factory() as session:
          repo = PostgresTaskRepository(session)
          claimed_task = repo.claim_next_task()
          assert claimed_task is not None
          assert claimed_task.task_id == sample_task.task_id
          assert claimed_task.attempt_count == 2
          assert isinstance(claimed_task.lease_owner, str)
          
          assert claimed_task.lease_owner
          assert claimed_task.lease_expires_at is not None
          assert claimed_task.lease_expires_at > datetime.now(timezone.utc)
          assert claimed_task.lease_owner != first_lease_owner
          second_lease_owner = claimed_task.lease_owner
        before_failure = datetime.now(timezone.utc)
        with session_factory() as session:
          repo = PostgresTaskRepository(session)  
          failed_task = repo.record_task_failure(claimed_task.task_id, "temporary timeout",claimed_task.lease_owner)
          after_failure = datetime.now(timezone.utc)
          assert failed_task is not None
          assert failed_task.status == TaskStatus.PENDING
          assert failed_task.last_error == "temporary timeout"
          assert failed_task.attempt_count == 2
          assert failed_task.next_retry_at is not None
          assert failed_task.next_retry_at>= before_failure + timedelta(seconds=4)
          assert failed_task.next_retry_at <= after_failure + timedelta(seconds=4)
          assert failed_task.lease_owner is None
          assert failed_task.lease_expires_at is None
        with session_factory() as session:
          record = session.get(TaskRecord, sample_task.task_id)
          record.next_retry_at = datetime.now(timezone.utc) - timedelta(seconds=3)
          session.commit()
        with session_factory() as session:
          repo = PostgresTaskRepository(session)  
          retried_task = repo.claim_next_task()
          assert retried_task is not None
          assert retried_task.attempt_count == 3
          assert retried_task.task_id == sample_task.task_id
          assert retried_task.status == TaskStatus.RUNNING
          assert isinstance(retried_task.lease_owner, str)
          assert retried_task.lease_owner
          assert retried_task.lease_expires_at is not None
          assert retried_task.lease_expires_at > datetime.now(timezone.utc)
          assert retried_task.lease_owner != second_lease_owner
          assert retried_task.lease_owner != first_lease_owner
        with session_factory() as session:
          repo = PostgresTaskRepository(session)  
          failed_task = repo.record_task_failure(retried_task.task_id, "permanent failure",retried_task.lease_owner)
          after_failure = datetime.now(timezone.utc)
          assert failed_task is not None
          assert failed_task.status == TaskStatus.FAILED
          assert failed_task.last_error == "permanent failure"
          assert failed_task.attempt_count == 3
          assert failed_task.next_retry_at is None
          assert failed_task.lease_owner is None
          assert failed_task.lease_expires_at is None
        with session_factory() as session:
          repo = PostgresTaskRepository(session)
          claimed_again_task = repo.claim_next_task()
          assert claimed_again_task is None
        with session_factory() as session:
          repo = PostgresTaskRepository(session)

          persisted_task = repo.get_task(sample_task.task_id)

          assert persisted_task is not None
          assert persisted_task.status == TaskStatus.FAILED
          assert persisted_task.attempt_count == 3
          assert persisted_task.lease_owner is None
          assert persisted_task.lease_expires_at is None    
  finally:
          with session_factory() as session:
              record = session.get(TaskRecord, sample_task.task_id)
  
              if record is not None:
                  session.delete(record)
                  session.commit()
def test_rejects_wrong_lease_owner(session_factory, sample_task): 
  try:
    with session_factory() as session:
      repo = PostgresTaskRepository(session)
      saved_task = repo.save_task(sample_task)
      assert saved_task is not None
      assert saved_task.task_id == sample_task.task_id
    with session_factory() as session:
      repo = PostgresTaskRepository(session)
      claimed_task = repo.claim_next_task()
      assert claimed_task is not None
      assert claimed_task.task_id == sample_task.task_id
      assert claimed_task.lease_owner is not None
      claimed_lease_owner = claimed_task.lease_owner
    with session_factory() as session:
      repo = PostgresTaskRepository(session)
      with pytest.raises(ValueError, match="Cannot record failure for task not owned by lease owner"):
        repo.record_task_failure(
        claimed_task.task_id,
        "temporary timeout",
        "invalid_owner",
        )
    with session_factory() as session:
        repo = PostgresTaskRepository(session)
        task = repo.get_task(claimed_task.task_id)
        assert task is not None
        assert task.lease_owner == claimed_lease_owner
        assert task.status == TaskStatus.RUNNING
        assert task.attempt_count == 1
        assert task.last_error is None
  finally:
    with session_factory() as session:
      record = session.get(TaskRecord, sample_task.task_id)
      if record is not None:
        session.delete(record)
        session.commit()
  
def test_rejects_expired_lease_on_completion(
    session_factory,
    sample_task,
):
  try:
    with session_factory() as session:
      repo = PostgresTaskRepository(session)
      saved_task = repo.save_task(sample_task)
      assert saved_task is not None
      assert saved_task.task_id == sample_task.task_id
    with session_factory() as session:
      repo = PostgresTaskRepository(session)
      claimed_task = repo.claim_next_task()
      assert claimed_task is not None
      assert claimed_task.task_id == sample_task.task_id
      assert claimed_task.lease_owner is not None
      claimed_lease_owner = claimed_task.lease_owner
    with session_factory() as session:
      statement = select(TaskRecord).where(TaskRecord.task_id == claimed_task.task_id).with_for_update()
      record = session.scalars(statement).one()
      record.lease_expires_at = datetime.now(timezone.utc) - timedelta(seconds=1)
      session.commit()
    with session_factory() as session:
      repo = PostgresTaskRepository(session)
      with pytest.raises(ValueError, match="Task lease is not longer valid"):
          repo.update_task_status(
              claimed_task.task_id,
              TaskStatus.COMPLETED,
              claimed_lease_owner
          )
    with session_factory() as session:
      repo = PostgresTaskRepository(session)
      task = repo.get_task(claimed_task.task_id)
      assert task is not None
      assert task.lease_owner == claimed_lease_owner
      assert task.status == TaskStatus.RUNNING
      assert task.attempt_count == 1
      assert task.lease_expires_at is not None
      assert task.lease_expires_at <= datetime.now(timezone.utc)
  finally:
    with session_factory() as session:
      record = session.get(TaskRecord, sample_task.task_id)
      if record is not None:
        session.delete(record)
        session.commit()
        
def test_recover_expired_task_with_attempts_remaining(
    session_factory,
    sample_task,
):  
    try:
      with session_factory() as session:
        repo = PostgresTaskRepository(session)
        saved_task = repo.save_task(sample_task)
        assert saved_task is not None
        assert saved_task.task_id == sample_task.task_id
      with session_factory() as session:
        repo = PostgresTaskRepository(session)
        claimed_task = repo.claim_next_task()
        assert claimed_task is not None
        assert claimed_task.task_id == sample_task.task_id
        assert claimed_task.lease_owner is not None
        assert claimed_task.attempt_count == 1
      with session_factory() as session:
        statement = select(TaskRecord).where(TaskRecord.task_id == claimed_task.task_id).with_for_update()
        record = session.scalars(statement).one()
        record.lease_expires_at = datetime.now(timezone.utc) - timedelta(seconds=1)
        session.commit()
      with session_factory() as session:
        repo = PostgresTaskRepository(session)
        recovered_count = repo.recover_expired_tasks()
        assert recovered_count == 1
      with session_factory() as session:
        repo = PostgresTaskRepository(session)
        task = repo.get_task(claimed_task.task_id)
        assert task is not None
        assert task.status == TaskStatus.PENDING
        assert task.attempt_count == 1
        assert task.next_retry_at is not None
        assert task.next_retry_at <= datetime.now(timezone.utc)
        assert task.lease_owner is None
        assert task.lease_expires_at is None
        assert task.last_error == "Worker lease expired"
      with session_factory() as session:
        repo = PostgresTaskRepository(session)
        task = repo.get_task(claimed_task.task_id)
        claimed_again = repo.claim_next_task()
        assert claimed_again is not None
        assert claimed_again.task_id == sample_task.task_id
        assert claimed_again.status == TaskStatus.RUNNING
        assert claimed_again.attempt_count == 2
        assert claimed_again.lease_owner is not None
        assert claimed_again.lease_owner != claimed_task.lease_owner
    finally:
      with session_factory() as session:
        record = session.get(TaskRecord, sample_task.task_id)
        if record is not None:
          session.delete(record)
          session.commit()
def test_recover_expired_task_after_max_attempts(
    session_factory,
    sample_task,
):
    try:
      with session_factory() as session:
        repo = PostgresTaskRepository(session)
        saved_task = repo.save_task(sample_task)
        assert saved_task is not None
        assert saved_task.task_id == sample_task.task_id  
      with session_factory() as session:
        repo = PostgresTaskRepository(session)
        claimed_task = repo.claim_next_task()
        assert claimed_task is not None
        assert claimed_task.task_id == sample_task.task_id
        assert claimed_task.lease_owner is not None
        assert claimed_task.status == TaskStatus.RUNNING
      with session_factory() as session:
        record = session.get(TaskRecord, sample_task.task_id)
        assert record is not None
        record.attempt_count = record.max_attempts
        record.lease_expires_at = datetime.now(timezone.utc) - timedelta(seconds=1)
        session.commit()
      with session_factory() as session:
        repo = PostgresTaskRepository(session)
        recovered_count = repo.recover_expired_tasks()
        assert recovered_count == 1
      with session_factory() as session:
        repo = PostgresTaskRepository(session)
        task = repo.get_task(sample_task.task_id)
        assert task is not None
        assert task.status == TaskStatus.FAILED
        assert task.attempt_count == task.max_attempts
        assert task.next_retry_at is None
        assert task.lease_owner is None
        assert task.lease_expires_at is None
        assert task.last_error == "Worker lease expired"
        
      
    finally:
      with session_factory() as session:
        record = session.get(TaskRecord, sample_task.task_id)
        if record is not None:
          session.delete(record)
          session.commit()