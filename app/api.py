from fastapi import Depends, HTTPException, status, APIRouter
from app.schemas import EventCreate, EventResponse
from app.service import EventService
from app.dependencies import get_service
from exceptions import NotFoundException
import uuid

router = APIRouter(prefix='/events', tags=['Events'])


@router.post('', status_code=status.HTTP_202_ACCEPTED, response_model=EventResponse)
async def create_event(body: EventCreate, service: EventService = Depends(get_service)):
    return await service.create_event(target_url=body.target_url, payload=body.payload)

@router.get('/{event_id}', status_code=status.HTTP_200_OK, response_model=EventResponse)
async def get_event(event_id: uuid.UUID, service: EventService = Depends(get_service)):
    try:
        return await service.get_event(event_id=event_id)
    except NotFoundException as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))



