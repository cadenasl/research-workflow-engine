
import os
import pytest
from sqlalchemy import create_engine, make_url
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