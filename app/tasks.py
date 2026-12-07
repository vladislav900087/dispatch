from app.celery_app import celery_app
from app.models import Event
from app.database import SyncSessionFactory
import uuid


@celery_app.task
def deliver_webhook(event_id: uuid.UUID) -> None:

    with SyncSessionFactory() as db:

        event = db.get(Event, event_id)
        if event is None:
            return None

    return None

