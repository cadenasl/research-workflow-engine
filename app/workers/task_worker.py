import logging
import time
from collections.abc import Callable
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.db.postgres_repository import PostgresTaskRepository
from app.models import TaskStatus, Task
from app.services.dataset_processor import execute_task

logger = logging.getLogger(__name__)



def process_one_task(
    session_factory: Callable[[], Session] = SessionLocal,
) -> bool:

    # Claim task
    with session_factory() as db_session:
        repository = PostgresTaskRepository(db_session)
        task = repository.claim_next_task()

    if task is None:
        return False
    if task.lease_owner is None:
        raise RuntimeError(
        f"Claimed task {task.task_id} has no lease owner"
        )

    try:
        execute_task(task)

    except Exception as exc:
        logger.exception("Error executing task %s", task.task_id)

        with session_factory() as db_session:
            repository = PostgresTaskRepository(db_session)
            updated_task = repository.record_task_failure(
                task.task_id,
                str(exc),
                task.lease_owner
            )

            if updated_task is None:
                raise RuntimeError(
                    f"Task {task.task_id} disappeared"
                )

    else:
        with session_factory() as db_session:
            repository = PostgresTaskRepository(db_session)
            updated_task = repository.update_task_status(
                task.task_id,
                TaskStatus.COMPLETED,
                task.lease_owner
            )

            if updated_task is None:
                raise RuntimeError(
                    f"Task {task.task_id} disappeared"
                )

    return True
def recover_tasks(
    session_factory: Callable[[], Session] = SessionLocal,
) -> int:
    with session_factory() as session:
        repository = PostgresTaskRepository(session)
        return repository.recover_expired_tasks()

def run_worker() -> None:
    logger.info("workers started")

    while True:
        try:
            # 1. Attempt to claim and process one task.
             recovered_count = recover_tasks()
            # 2. If no pending task exists, wait 2 seconds.
             if recovered_count > 0:
                 logger.info("Recovered %d expired tasks", recovered_count)
             processed=process_one_task()
             if not processed:
                 time.sleep(2)
             

        except Exception:
            # 4. Log unexpected worker errors.
            logger.exception("worker failed")
            # 5. Wait 2 seconds before retrying.
            time.sleep(2)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_worker()
