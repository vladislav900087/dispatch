from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import HttpUrl
from app.models import Event
from app.tasks import deliver_webhook
from exceptions import NotFoundException
import uuid

class EventService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_event(self, target_url: HttpUrl, payload: dict) -> Event:



        event = Event(target_url=str(target_url), payload=payload)

        self.db.add(event)
        await self.db.commit()
        await self.db.refresh(event)

        deliver_webhook.delay(str(event.id))

        return event

    async def get_event(self, event_id: uuid.UUID) -> Event | None:

        event = await self.db.get(Event, event_id)

        if event is None:
            raise NotFoundException('Event not found')


        return event



