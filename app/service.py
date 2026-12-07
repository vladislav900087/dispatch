from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import HttpUrl
from app.models import Event


class EventService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_event(self, target_url: HttpUrl, payload: dict) -> Event:



        event = Event(target_url=str(target_url), payload=payload)

        self.db.add(event)
        await self.db.commit()
        await self.db.refresh(event)

        return event

