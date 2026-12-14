from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.auth import get_current_user
from backend.api.dependencies import get_session
from backend.models.user import User
from backend.schemas.offer import OfferResponse, OfferUpdate
from backend.services import offer as offer_service

router = APIRouter(prefix="/offers", tags=["Offers"])


@router.get("/me", response_model=list[OfferResponse])
async def list_own_offers(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await offer_service.list_own_offers(
        current_user, session, limit=limit, offset=offset
    )


@router.patch("/{offer_id}", response_model=OfferResponse)
async def update_offer(
    offer_id: UUID,
    data: OfferUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await offer_service.update_offer(offer_id, data, current_user, session)


@router.post("/{offer_id}/accept", response_model=OfferResponse)
async def accept_offer(
    offer_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await offer_service.accept_offer(offer_id, current_user, session)


@router.post("/{offer_id}/reject", response_model=OfferResponse)
async def reject_offer(
    offer_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await offer_service.reject_offer(offer_id, current_user, session)
