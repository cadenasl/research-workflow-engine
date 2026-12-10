
from app.models import Task


def execute_task(task: Task) -> None:
    """
    Execute a dataset-processing task.

    Raises an exception if processing fails.
    """

    # 1. Read task.payload.operation
    operation=task.payload.operation
    # 2. If operation is "validate":
    #       Simulate dataset validation
    if operation == "validate":
      print(f"Validating dataset {task.payload.dataset_id}")
    # 3. If operation is "transform":
    #       Simulate dataset transformation
    elif operation == "transform":
      print(f"transforming dataset {task.payload.dataset_id}")
    # 4. Raise an exception for unsupported operations
    else:
       raise ValueError(
        f"Unsupported operation: {operation}"
    )
