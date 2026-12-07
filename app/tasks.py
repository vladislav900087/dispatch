from app.celery_app import celery_app
from app.models import Event, EventStatus
from app.database import SyncSessionFactory
import uuid
import httpx



@celery_app.task(
    max_retries=5,
    bind=True
)
def deliver_webhook(self, event_id: str) -> None:

    with SyncSessionFactory() as db:

        event = db.get(Event, uuid.UUID(event_id))
        if event is None:
            return None

        event.status = EventStatus.PROCESSING
        event.attempts += 1

        target_url = event.target_url
        payload = event.payload


        db.commit()

    try:
        response = httpx.post(
            url=target_url,
                json=payload,
                timeout=5.0
            )

        response.raise_for_status()
    except (httpx.RequestError, httpx.HTTPStatusError) as exc:
        retryable = isinstance(exc, httpx.RequestError)

        if isinstance(exc, httpx.HTTPStatusError):
            status_code = exc.response.status_code
            retryable = status_code == 429 or 500 <= status_code < 600

        can_retry = self.request.retries < self.max_retries and retryable
        with SyncSessionFactory() as db:

            event = db.get(Event, uuid.UUID(event_id))
            if event is None:
                return None


            if can_retry:
                event.status = EventStatus.RETRYING
            else:
                event.status = EventStatus.FAILED

            event.last_error = str(exc)

            db.commit()
        if can_retry:
            countdown = 2 ** (self.request.retries + 1)
            raise self.retry(exc=exc, countdown=countdown)
        else:
            raise




    with SyncSessionFactory() as db:
        event = db.get(Event, uuid.UUID(event_id))

        if event is None:
            return None

        event.status = EventStatus.DELIVERED
        event.last_error = None

        db.commit()

    return None



