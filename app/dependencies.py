
from typing import Annotated
from fastapi import Depends
from app.services.task_service import TaskService
from collections.abc import Generator
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.db.postgres_repository import PostgresTaskRepository


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        db.rollback()
        raise
    finally:
        db.close()

def get_task_service(
    db: Annotated[Session, Depends(get_db)]
) -> TaskService:
    # 1. Create a PostgresTaskRepository using db
    postgres_task_repository = PostgresTaskRepository(db)

    # 2. Inject it into TaskService
    task_service = TaskService(postgres_task_repository)
    # 3. Return the TaskService
    return task_service

