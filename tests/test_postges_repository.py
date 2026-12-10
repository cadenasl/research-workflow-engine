
import os
import pytest
from datetime import datetime, timezone
from uuid import uuid4
from app.models import Task, TaskType, TaskStatus
from app.schemas import ProcessDatasetPayload
from app.db.postgres_repository import PostgresTaskRepository
from app.db.models import TaskRecord
from sqlalchemy import create_engine, delete, make_url
from sqlalchemy.orm import sessionmaker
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
def test_task_persists_across_sessions(session_factory, sample_task):
    # 1. Construct a valid Task.
    try:
        # 2. Open a database session and save the task.
        with session_factory() as db_session:
            repository = PostgresTaskRepository(db_session)
            repository.save_task(sample_task)

        # 3. Open a new session and retrieve the task.
        with session_factory() as db_session:
            repository = PostgresTaskRepository(db_session)
            retrieved_task = repository.get_task(sample_task.task_id)

        assert retrieved_task is not None
        assert retrieved_task.task_id == sample_task.task_id
        assert retrieved_task.task_type == sample_task.task_type
        assert retrieved_task.payload == sample_task.payload
        assert retrieved_task.status == sample_task.status
        assert retrieved_task.created_at == sample_task.created_at
    finally:
        with session_factory() as session:
            session.execute(
                delete(TaskRecord).where(
                    TaskRecord.task_id == sample_task.task_id
                )
            )
            session.commit()
def test_get_nonexistent_task_returns_none(session_factory):
    missing_task_id = uuid4()

    with session_factory() as session:
        repository = PostgresTaskRepository(session)

        # Retrieve the nonexistent task.
        # Assert that the result is None.
        retrieved_task = repository.get_task(missing_task_id)
        assert retrieved_task is None

def test_list_all_tasks(session_factory, sample_task):
    try:
        # Save sample_task using the repository.
        with session_factory() as session:
            repository = PostgresTaskRepository(session)
            repository.save_task(sample_task)

        

        with session_factory() as session:
            repository = PostgresTaskRepository(session)
            all_tasks = repository.list_all_tasks()
            assert any(task.task_id == sample_task.task_id for task in all_tasks)
    finally:
        # Delete only the task created by this test.
        with session_factory() as session:
            session.execute(
                delete(TaskRecord).where(
                    TaskRecord.task_id == sample_task.task_id
                )
            )
            session.commit()

def test_update_task_status(session_factory, sample_task):
    try:
        # 1. Save sample_task with PENDING status.
        current_id=sample_task.task_id
        with session_factory() as session:
            repository=PostgresTaskRepository(session)
            repository.save_task(sample_task)
            

        # 2. Open a new session.
        with session_factory() as session:
            repository=PostgresTaskRepository(session)
            
        # 3. Update its status to RUNNING.
            updated_task = repository.update_task_status(
            current_id,
            TaskStatus.RUNNING,
            )

            assert updated_task is not None
            assert updated_task.status == TaskStatus.RUNNING

    finally:
       with session_factory() as session:
                   session.execute(
                       delete(TaskRecord).where(
                           TaskRecord.task_id == sample_task.task_id
                       )
                   )
                   session.commit()
def test_update_nonexistent_task_returns_none(session_factory):
    missing_id = uuid4()

    with session_factory() as session:
        repository = PostgresTaskRepository(session)

        result = repository.update_task_status(
            missing_id,
            TaskStatus.RUNNING,
        )

        assert result is None
    
def test_claim_next_task(session_factory, sample_task):
    try:
        # 1. Save a PENDING task.
        with session_factory() as db_session:
            repository=PostgresTaskRepository(db_session)
            repository.save_task(sample_task)   

        # 2. Claim it in another session.
        with session_factory() as db_session:
            repository=PostgresTaskRepository(db_session)
            running_task=repository.claim_next_task()
            
        # 3. Assert the claimed task has RUNNING status.
            assert running_task is not None
            assert running_task.task_id == sample_task.task_id
            assert running_task.status==TaskStatus.RUNNING
        # 4. Retrieve it in another session.
        # 5. Assert the persisted status is RUNNING.
        with session_factory() as db_session:
         repository=PostgresTaskRepository(db_session)
         obtainedTask=repository.claim_next_task()   
         assert obtainedTask is None
        # 6. Verify the same task cannot be claimed again.
        

        
    finally:
        # Delete the task created by the test.
       with session_factory() as session:
                          session.execute(
                              delete(TaskRecord).where(
                                  TaskRecord.task_id == sample_task.task_id
                              )
                          )
                          session.commit()