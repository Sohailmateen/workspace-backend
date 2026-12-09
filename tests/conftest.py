# tests/conftest.py
import os
from dotenv import load_dotenv
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

# Import models first so all tables are registered on Base.metadata
from workspace_backend.database.connection import get_db, Base
from workspace_backend.main import app

load_dotenv()

DEFAULT_TEST_DB_URL = (
    "postgresql+psycopg://postgres:postgres@localhost:5432/workspace_backend_test"
)
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")
if not TEST_DATABASE_URL:
    raise RuntimeError(
        "TEST_DATABASE_URL is not set. Add it to your .env file or environment."
    )


def _assert_safe_test_database(url: str) -> None:
    db_name = url.rsplit("/", 1)[-1].split("?", 1)[0]
    if "test" not in db_name.lower():
        raise RuntimeError(
            f"Refusing to run tests against non-test database: '{db_name}' in '{url}'"
        )


@pytest.fixture(scope="session")
def pg_engine():
    _assert_safe_test_database(TEST_DATABASE_URL)
    engine = create_engine(TEST_DATABASE_URL, echo=False)
    Base.metadata.create_all(bind=engine)
    try:
        yield engine
    finally:
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture
def db_session(pg_engine) -> Generator[Session, None, None]:
    connection = pg_engine.connect()
    outer_transaction = connection.begin()

    TestingSessionLocal = sessionmaker(
        bind=connection,
        autoflush=False,
        autocommit=False,
    )
    session = TestingSessionLocal()
    session.begin_nested()

    @event.listens_for(session, "after_transaction_end")
    def restart_savepoint(sess: Session, trans) -> None:
        if trans.nested and not sess.in_nested_transaction():
            sess.begin_nested()

    try:
        yield session
    finally:
        session.close()
        outer_transaction.rollback()
        connection.close()


@pytest.fixture
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()