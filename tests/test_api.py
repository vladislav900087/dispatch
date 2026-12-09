from unittest.mock import patch
from app.models import Event
import uuid


async def test_get_health(client):

    response = await client.get('/health')

    assert response.status_code == 200

    assert response.json() == {'status': 'ok'}



async def test_create_event(client, db):

        with patch("app.service.deliver_webhook") as mock_task:
            response = await client.post('/events', json={'target_url': "https://example.com/", "payload": {"message": "Hello"}})

            assert response.status_code == 202
            assert response.json()['status'] == "pending"
            assert response.json()['attempts'] == 0

            mock_task.delay.assert_called_once_with(
                response.json()["id"]
            )

            event_id = uuid.UUID(response.json()['id'])

            event = await db.get(Event, event_id)

            assert event is not None
            assert event.payload == {'message': 'Hello'}

async def test_get_event(client, db):

    with patch("app.service.deliver_webhook") as mock_task:
        create_response = await client.post('/events', json={'target_url': 'https://example.com/', 'payload': {'message': 'Hello'}})

        assert create_response.status_code == 202
        assert create_response.json()['status'] == 'pending'
        assert create_response.json()['attempts'] == 0

        mock_task.delay.assert_called_once_with(
            create_response.json()['id']
        )
    event_id = uuid.UUID(create_response.json()['id'])

    get_response = await client.get(f'/events/{event_id}')

    assert get_response.status_code == 200
    assert get_response.json()['status'] == 'pending'
    assert get_response.json()['attempts'] == 0
    assert get_response.json()['payload'] == {'message': 'Hello'}


async def test_get_non_existent_event(client, db):

    uid = uuid.uuid4()

    response = await client.get(f'/events/{uid}')

    assert response.status_code == 404
    assert response.json() == {'detail': 'Event not found'}














