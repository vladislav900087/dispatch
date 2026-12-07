from pydantic import BaseModel, ConfigDict, HttpUrl
from app.models import EventStatus
import uuid
from datetime import datetime


class EventResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    target_url: HttpUrl
    payload: dict
    status: EventStatus
    attempts: int
    last_error: str | None
    created_at: datetime
    updated_at: datetime


class EventCreate(BaseModel):
    target_url: HttpUrl
    payload: dict




