from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.auth import get_current_user
from backend.api.dependencies import get_session
from backend.models.request import RequestStatus
from backend.models.user import User
from backend.schemas.offer import OfferCreate, OfferResponse
from backend.schemas.request import (
    ServiceRequestCreate,
    ServiceRequestResponse,
    ServiceRequestUpdate,
)
from backend.services import offer as offer_service
from backend.services import request as request_service

router = APIRouter(prefix="/requests", tags=["Requests"])


@router.post("", response_model=ServiceRequestResponse, status_code=status.HTTP_201_CREATED)
async def create_request(
    data: ServiceRequestCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await request_service.create_request(data, current_user, session)


@router.get("", response_model=list[ServiceRequestResponse])
async def list_open_requests(
    category_id: UUID | None = None,
    city_id: UUID | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_session),
):
    return await request_service.list_requests(
        session,
        status=RequestStatus.OPEN,
        category_id=category_id,
        city_id=city_id,
        limit=limit,
        offset=offset,
    )


@router.get("/me", response_model=list[ServiceRequestResponse])
async def list_own_requests(
    request_status: RequestStatus | None = Query(default=None, alias="status"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await request_service.list_requests(
        session,
        status=request_status,
        customer_id=current_user.id,
        limit=limit,
        offset=offset,
    )


@router.get("/{request_id}", response_model=ServiceRequestResponse)
async def read_request(request_id: UUID, session: AsyncSession = Depends(get_session)):
    return await request_service.get_request(request_id, session)


@router.patch("/{request_id}", response_model=ServiceRequestResponse)
async def update_request(
    request_id: UUID,
    data: ServiceRequestUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await request_service.update_request(request_id, data, current_user, session)


@router.post("/{request_id}/cancel", response_model=ServiceRequestResponse)
async def cancel_request(
    request_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await request_service.cancel_request(request_id, current_user, session)


@router.post("/{request_id}/complete", response_model=ServiceRequestResponse)
async def complete_request(
    request_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await request_service.complete_request(request_id, current_user, session)


@router.post(
    "/{request_id}/offers",
    response_model=OfferResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_offer(
    request_id: UUID,
    data: OfferCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await offer_service.create_offer(request_id, data, current_user, session)


@router.get("/{request_id}/offers", response_model=list[OfferResponse])
async def list_request_offers(
    request_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await offer_service.list_request_offers(request_id, current_user, session)
