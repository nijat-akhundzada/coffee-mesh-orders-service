import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from repository.models import Base
from repository.unit_of_work import UnitOfWork
from web.api.api import get_unit_of_work
from web.app import app


@pytest.fixture(scope="session")
def engine():
    return create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})


@pytest.fixture(scope="session")
def tables(engine):
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


@pytest.fixture
def db_session(engine, tables):
    """Returns an sqlalchemy session, and after the test tears down everything properly."""
    connection = engine.connect()
    # begin the nested transaction
    transaction = connection.begin()
    # use the connection with the already started transaction
    session_maker = sessionmaker(bind=connection)
    session = session_maker()

    yield session

    session.close()
    # roll back the broader transaction
    transaction.rollback()
    # put back the connection to the connection pool
    connection.close()


@pytest.fixture
def client(db_session):
    def get_unit_of_work_override():
        class MockUnitOfWork(UnitOfWork):
            def __init__(self):
                self.session_maker = lambda: db_session

        with MockUnitOfWork() as uow:
            yield uow

    app.dependency_overrides[get_unit_of_work] = get_unit_of_work_override

    with TestClient(app) as test_client:
        yield test_client

    del app.dependency_overrides[get_unit_of_work]
