from unittest.mock import patch

from app.workers.task_worker import process_one_task


def test_no_task_available():
    with patch("app.workers.task_worker.SessionLocal"):
        with patch(
            "app.workers.task_worker.PostgresTaskRepository"
        ) as mock_repository_class:

            mock_repository = mock_repository_class.return_value
            mock_repository.claim_next_task.return_value = None

            result = process_one_task()

            assert result is False
            mock_repository.claim_next_task.assert_called_once()

from uuid import uuid4
from unittest.mock import MagicMock, patch

from app.models import TaskStatus
from app.workers.task_worker import process_one_task


def test_worker_marks_task_completed_on_success():
    mock_task = MagicMock()
    mock_task.task_id = uuid4()
    mock_task.status = TaskStatus.RUNNING

    with (
        patch("app.workers.task_worker.SessionLocal"),
        patch(
            "app.workers.task_worker.PostgresTaskRepository"
        ) as mock_repository_class,
        patch(
            "app.workers.task_worker.execute_task"
        ) as mock_execute,
    ):
        mock_repository = mock_repository_class.return_value
        mock_repository.claim_next_task.return_value = mock_task

        # Simulate a successful status update.
        mock_repository.update_task_status.return_value = mock_task

        result = process_one_task()

        assert result is True

        mock_repository.claim_next_task.assert_called_once()
        mock_execute.assert_called_once_with(mock_task)

        mock_repository.update_task_status.assert_called_once_with(
            mock_task.task_id,
            TaskStatus.COMPLETED,
        )
def test_worker_marks_task_failed_on_exception():
  mock_task=MagicMock()
  mock_task.task_id=uuid4()
  mock_task.status=TaskStatus.RUNNING
  with (
          patch("app.workers.task_worker.SessionLocal"),
          patch(
              "app.workers.task_worker.PostgresTaskRepository"
          ) as mock_repository_class,
          patch(
              "app.workers.task_worker.execute_task"
          ) as mock_execute,
      ):
        mock_repository=mock_repository_class.return_value
        mock_repository.claim_next_task.return_value=mock_task
        
        mock_repository.update_task_status.return_value=mock_task
        
       
        mock_execute.side_effect = RuntimeError("processing failed")


        result = process_one_task()

        assert result is True
        mock_execute.assert_called_once_with(mock_task)
        mock_repository.update_task_status.assert_called_once_with(
          mock_task.task_id,
          TaskStatus.FAILED,
        )