from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession
)
from sqlalchemy.orm import DeclarativeBase
from app.settings import settings
from collections.abc import AsyncGenerator

# sync db session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


engine = create_async_engine(settings.database_url)


SessionFactory = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass

# sync session
sync_engine = create_engine(settings.sync_database_url)
SyncSessionFactory = sessionmaker(sync_engine)





