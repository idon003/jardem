from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.auth import get_current_user
from backend.api.dependencies import get_session
from backend.models.user import User
from backend.schemas.request import ServiceRequestCreate, ServiceRequestResponse
from backend.services.request import (
    create_request,
    get_open_requests,
    get_request_by_id,
)

router = APIRouter(prefix="/requests", tags=["Requests"])


@router.post(
    "",
    response_model=ServiceRequestResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_service_request(
    request_data: ServiceRequestCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    try:
        return await create_request(request_data, current_user, session)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("", response_model=list[ServiceRequestResponse])
async def list_requests(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_session),
):
    return await get_open_requests(session, limit, offset)


@router.get("/{request_id}", response_model=ServiceRequestResponse)
async def get_request(
    request_id: UUID,
    session: AsyncSession = Depends(get_session),
):
    service_request = await get_request_by_id(request_id, session)

    if service_request is None:
        raise HTTPException(status_code=404, detail="Заявка не найдена")

    return service_request
