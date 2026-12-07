from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import SessionFactory
from app.service import EventService
from fastapi import Depends

# database session dependency

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with SessionFactory() as session:
        yield session

def get_service(db: AsyncSession = Depends(get_session)) -> EventService:
    return EventService(db=db)
