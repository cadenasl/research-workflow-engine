
import datetime
import os
import pytest
from sqlalchemy import create_engine, make_url
from sqlalchemy.orm import sessionmaker
from app.models import Task, TaskType, TaskStatus
from app.schemas import ProcessDatasetPayload

from uuid import uuid4
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()
@pytest.fixture
def session_factory():
    database_url = make_url(os.environ["TEST_DATABASE_URL"])

    # Prevent tests from modifying the development database.
    if database_url.database != "workflow_test_db":
        raise RuntimeError(
            "Integration tests must use workflow_test_db"
        )

    engine = create_engine(database_url)
    try:
        yield sessionmaker(bind=engine, expire_on_commit=False)
    finally:
        engine.dispose()
        
@pytest.fixture
def sample_task() -> Task:
    return Task(
        task_id=uuid4(),
        task_type=TaskType.PROCESS_DATASET,
        payload=ProcessDatasetPayload(
            dataset_id="ds-123",
            operation="validate",
        ),
        status=TaskStatus.PENDING,
        created_at=datetime.now(timezone.utc),
    )