import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.settings import settings
from app.database import Base
from app.models import Event
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.dependencies import get_session

# async session setup
test_engine = create_async_engine(settings.test_database_url, poolclass=NullPool)
TestSessionFactory = async_sessionmaker(test_engine, expire_on_commit=False)

# sync session setup
sync_test_engine = create_engine(settings.sync_database_url, poolclass=NullPool)
SyncTestSessionFactory = sessionmaker(sync_test_engine)


@pytest.fixture
async def db(setup_database):
    async with TestSessionFactory() as session:
        yield session


@pytest.fixture(autouse=True)
async def setup_database():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def client(db):

    async def override_get_session():
        yield db

    app.dependency_overrides[get_session] = override_get_session
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            yield client
    finally:
        app.dependency_overrides.clear()




