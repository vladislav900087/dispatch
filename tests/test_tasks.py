from unittest.mock import patch
from app.models import Event, EventStatus
import httpx
from app.tasks import deliver_webhook
from tests.conftest import SyncTestSessionFactory
import httpx
import uuid
import pytest
from celery.exceptions import Retry



async def test_successful_delivery():
    with SyncTestSessionFactory() as db:
        event = Event(
            target_url="https://example.com",
            payload={'message': 'Hello'}
        )
        db.add(event)
        db.commit()
        db.refresh(event)

    event_id = str(event.id)

    with patch("app.tasks.SyncSessionFactory", SyncTestSessionFactory):
        with patch("app.tasks.httpx.post") as mock_post:
            mock_post.return_value = httpx.Response(status_code=200, request=httpx.Request(method='POST', url="https://example.com"))

            deliver_webhook.run(event_id)

    with SyncTestSessionFactory() as db:
        event = db.get(Event, uuid.UUID(event_id))

        assert event is not None
        assert event.status == EventStatus.DELIVERED
        assert event.attempts == 1
        assert event.last_error is None


async def test_permanent_failure():

    with SyncTestSessionFactory() as db:
        event = Event(
            target_url="https://example.com",
            payload={'message': 'Hello'}
        )

        db.add(event)
        db.commit()
        db.refresh(event)

    event_id = str(event.id)

    with patch('app.tasks.SyncSessionFactory', SyncTestSessionFactory):

        with patch('app.tasks.httpx.post') as mock_post:
            mock_post.return_value = httpx.Response(
                status_code=404,
                request=httpx.Request("POST", "https://example.com")
            )
        with pytest.raises(httpx.HTTPStatusError):
            deliver_webhook.run(event_id)


    with patch('app.tasks.SyncSessionFactory', SyncTestSessionFactory):

        event = db.get(Event, uuid.UUID(event_id))

        assert event is not None
        assert event.status == EventStatus.FAILED
        assert event.attempts == 1
        assert event.last_error is not None


def test_retryable_failure():

    with SyncTestSessionFactory() as db:

        event = Event(
            target_url="https://example.com",
            payload={'message': "Hello"}
        )

        db.add(event)
        db.commit()
        db.refresh(event)

    event_id = str(event.id)

    with patch('app.tasks.SyncSessionFactory', SyncTestSessionFactory):
        with patch("app.tasks.httpx.post") as mock_post:
            mock_post.return_value = httpx.Response(
                status_code=503,
                request=httpx.Request("POST", "https://example.com/")
            )

            with patch.object(
                deliver_webhook,
                "retry",
                side_effect=Retry()
            ) as mock_retry:
                with pytest.raises(Retry):
                    deliver_webhook.run(event_id)
                mock_retry.assert_called_once()


    with SyncTestSessionFactory() as db:

        event = db.get(Event, uuid.UUID(event_id))

        assert event is not None
        assert event.status == EventStatus.RETRYING
        assert event.attempts == 1
        assert event.last_error is not None


def test_retry_exhaustion():

    with SyncTestSessionFactory() as db:

        event = Event(
            target_url="https://example.com",
            payload={'message': 'Hello'}
        )

        db.add(event)
        db.commit()
        db.refresh(event)


    event_id = str(event.id)

    with patch("app.tasks.SyncSessionFactory", SyncTestSessionFactory):
        with patch("app.tasks.httpx.post") as mock_post:
            mock_post.return_value = httpx.Response(
                status_code=503,
                request=httpx.Request("POST", "https://example.com/")
            )
            with patch.object(
                deliver_webhook.request,
                "retries",
                5
            ):
                with pytest.raises(httpx.HTTPStatusError):
                    deliver_webhook.run(event_id)


    with SyncTestSessionFactory() as db:
        event = db.get(Event, uuid.UUID(event_id))

        assert event is not None
        assert event.status == EventStatus.FAILED
        assert event.attempts == 1

        assert event.last_error is not None













