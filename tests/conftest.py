import os

import pytest


os.environ["DATABASE_URL"] = "sqlite:///./test_cloud_security.db"
os.environ["JWT_SECRET_KEY"] = "test-secret"


@pytest.fixture(autouse=True)
def reset_database():
    from app.database import Base, engine

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def anyio_backend():
    return "asyncio"
