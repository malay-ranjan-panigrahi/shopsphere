import pytest

from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from fastapi.testclient import TestClient

from app.core.config import settings
from app.db.session import get_db
from app.main import app


# Always use a dedicated test database.
TEST_DATABASE_URL = make_url(settings.DATABASE_URL).set(
    database="shopsphere_test_db"
)

if TEST_DATABASE_URL.database != "shopsphere_test_db":
    raise RuntimeError("Unsafe test database configuration")


@pytest.fixture(scope="session")
def test_engine():

    engine = create_engine(
        TEST_DATABASE_URL,
        pool_pre_ping=True
    )

    yield engine

    engine.dispose()


@pytest.fixture
def db_session(test_engine):

    connection = test_engine.connect()

    # Start an outer transaction for test isolation.
    outer_transaction = connection.begin()

    TestingSessionLocal = sessionmaker(
        bind=connection,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint"
    )

    db = TestingSessionLocal()

    yield db

    db.close()

    # Undo all database changes made during the test.
    outer_transaction.rollback()

    connection.close()


@pytest.fixture
def client(db_session):

    original_overrides = app.dependency_overrides.copy()

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(original_overrides)