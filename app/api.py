from fastapi import Depends, HTTPException, status, APIRouter
from app.schemas import EventCreate, EventResponse
from app.service import EventService
from app.dependencies import get_service

router = APIRouter(prefix='/events', tags=['Events'])


@router.post('', status_code=status.HTTP_202_ACCEPTED, response_model=EventResponse)
async def create_event(body: EventCreate, service: EventService = Depends(get_service)):
    return await service.create_event(target_url=body.target_url, payload=body.payload)

