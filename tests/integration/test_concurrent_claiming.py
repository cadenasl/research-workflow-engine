from concurrent.futures import ThreadPoolExecutor
from threading import Event

from sqlalchemy import delete, select
from uuid import UUID
from app.db.models import TaskRecord
from app.db.postgres_repository import PostgresTaskRepository
from app.models import TaskStatus


def hold_task_lock(
    session_factory,
    task_id: UUID,
    lock_acquired: Event,
    release_lock: Event,
) -> None:
    with session_factory() as session:
        with session.begin():
            statement = (
                select(TaskRecord)
                .where(TaskRecord.task_id == task_id)
                .with_for_update()
            )

            record = session.scalars(statement).one()

            # Tell the test that Worker A has the lock
            lock_acquired.set()

            # Wait until the test allows Worker A to finish
            if not release_lock.wait(timeout=10):
                raise TimeoutError("Timed out waiting to release lock")

            # Update the task before committing
            record.status = TaskStatus.RUNNING.value


def test_skip_locked_prevents_double_claim(session_factory, sample_task):
    lock_acquired = Event()
    release_lock = Event()

    try:
        # Save a pending task.
        with session_factory() as session:
            repository = PostgresTaskRepository(session)
            repository.save_task(sample_task)

        with ThreadPoolExecutor(max_workers=1) as executor:
            # Worker A locks the task and waits.
            future = executor.submit(
                hold_task_lock,
                session_factory,
                sample_task.task_id,
                lock_acquired,
                release_lock,
            )

            try:
                # Wait until Worker A has the lock.
                assert lock_acquired.wait(timeout=5)

                # Worker B tries to claim a task.
                with session_factory() as session:
                    repository = PostgresTaskRepository(session)
                    claimed_task = repository.claim_next_task()

                assert claimed_task is None
            finally:
                # Let Worker A finish, even if the assertion fails.
                release_lock.set()

            # Wait for Worker A and surface any errors.
            future.result()

        # Worker A should have marked the task as running.
        with session_factory() as session:
            repository = PostgresTaskRepository(session)
            retrieved_task = repository.get_task(sample_task.task_id)

            assert retrieved_task is not None
            assert retrieved_task.status == TaskStatus.RUNNING

    finally:
        # Clean up the task.
        with session_factory() as session:
            record = session.get(TaskRecord, sample_task.task_id)

            if record is not None:
                session.delete(record)
                session.commit()
