
import logging
import time
from collections.abc import Callable
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.db.postgres_repository import PostgresTaskRepository
from app.models import TaskStatus, Task
from app.services.dataset_processor import execute_task

logger = logging.getLogger(__name__)


def process_one_task( session_factory: Callable[[], Session] = SessionLocal,) -> bool:
    """
    Claims and executes one task.
    Returns False if no task is available.
    Returns True if a task was claimed.
    """

    # Step 1: Open Session A.
    # Claim the next PENDING task.
    
    with session_factory() as db_session:
    # Step 2: If there is no task, return False.
     repository= PostgresTaskRepository(db_session)
     task=repository.claim_next_task()
    if not task:
        return False
    # Step 3: Close Session A before executing.
    # Step 4: Execute the task.
    # Catch processing exceptions and log them.
    try:
        execute_task(task)
    except Exception as e:
        logger.error("Error executing task %s: %s", task.task_id, str(e))
        final_status = TaskStatus.FAILED
    else:
        final_status = TaskStatus.COMPLETED
    # Step 5: Open Session B.
    # Update status to COMPLETED or FAILED.
    with session_factory() as db_session:
        repository = PostgresTaskRepository(db_session)
        updated_task = repository.update_task_status(task.task_id, final_status)
        if updated_task is None:
            raise RuntimeError(
                f"Task {task.task_id} disappeared"
            )
    # Step 6: Return True.
    return True

def run_worker() -> None:
    logger.info("workers started")
    
    while True:
        try:
            # 1. Attempt to claim and process one task.
            processed=process_one_task()
            # 2. If no pending task exists, wait 2 seconds.
            if  not processed:
                time.sleep(2)
            
            

        except Exception:
            # 4. Log unexpected worker errors.
                logger.exception("worker failed")
            # 5. Wait 2 seconds before retrying.
                time.sleep(2)
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_worker()