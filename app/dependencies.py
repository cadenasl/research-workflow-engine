
from app.taskRepository import TaskRepository
from app.services.task_service import TaskService
from collections.abc import Generator
from sqlalchemy.orm import Session
from app.db.session import SessionLocal

_repository = TaskRepository()


def get_task_service() -> TaskService:
    return TaskService(_repository)

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        db.rollback()
        raise
    finally:
        db.close()
