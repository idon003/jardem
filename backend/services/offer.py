from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.exceptions.base import ConflictError, ForbiddenError, NotFoundError
from backend.models.offer import Offer, OfferStatus
from backend.models.request import RequestStatus, ServiceRequest
from backend.models.user import User
from backend.schemas.offer import OfferCreate, OfferUpdate
from backend.services.provider import find_provider, get_own_provider
from backend.services.request import get_request, lock_request


async def create_offer(
    request_id: UUID, data: OfferCreate, user: User, session: AsyncSession
) -> Offer:
    provider = await get_own_provider(user, session)
    service_request = await lock_request(request_id, session)
    if service_request.customer_id == user.id:
        raise ForbiddenError("Нельзя откликнуться на собственную заявку")
    if service_request.status != RequestStatus.OPEN:
        raise ConflictError("Заявка уже закрыта для предложений")

    offer = Offer(request_id=request_id, provider_id=provider.id, **data.model_dump())
    session.add(offer)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise ConflictError("Вы уже отправили предложение на эту заявку")
    await session.refresh(offer)
    return offer


async def list_request_offers(
    request_id: UUID, user: User, session: AsyncSession
) -> list[Offer]:
    """The customer sees every offer, a provider sees only their own."""
    service_request = await get_request(request_id, session)
    query = select(Offer).where(Offer.request_id == request_id)

    if service_request.customer_id != user.id:
        provider = await find_provider(user, session)
        if provider is None:
            raise ForbiddenError("Нет доступа к предложениям этой заявки")
        query = query.where(Offer.provider_id == provider.id)

    result = await session.scalars(query.order_by(Offer.created_at, Offer.id))
    return list(result.all())


async def list_own_offers(
    user: User, session: AsyncSession, *, limit: int, offset: int
) -> list[Offer]:
    provider = await get_own_provider(user, session)
    result = await session.scalars(
        select(Offer)
        .where(Offer.provider_id == provider.id)
        .order_by(Offer.created_at.desc(), Offer.id)
        .limit(limit)
        .offset(offset)
    )
    return list(result.all())


async def _lock_offer(
    offer_id: UUID, session: AsyncSession
) -> tuple[Offer, ServiceRequest]:
    """Lock the parent request, then read the offer as it is under that lock."""
    request_id = await session.scalar(
        select(Offer.request_id).where(Offer.id == offer_id)
    )
    if request_id is None:
        raise NotFoundError("Предложение не найдено")
    service_request = await lock_request(request_id, session)
    offer = await session.get(Offer, offer_id, populate_existing=True)
    return offer, service_request


def _require_pending(offer: Offer) -> None:
    if offer.status != OfferStatus.PENDING:
        raise ConflictError("Предложение уже рассмотрено")


async def update_offer(
    offer_id: UUID, data: OfferUpdate, user: User, session: AsyncSession
) -> Offer:
    provider = await get_own_provider(user, session)
    offer, _ = await _lock_offer(offer_id, session)
    if offer.provider_id != provider.id:
        raise ForbiddenError("Это чужое предложение")
    _require_pending(offer)

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(offer, key, value)
    await session.commit()
    await session.refresh(offer)
    return offer


async def accept_offer(offer_id: UUID, user: User, session: AsyncSession) -> Offer:
    offer, service_request = await _lock_offer(offer_id, session)
    if service_request.customer_id != user.id:
        raise ForbiddenError("Это чужая заявка")
    if service_request.status != RequestStatus.OPEN:
        raise ConflictError("Исполнитель по этой заявке уже выбран или она закрыта")
    _require_pending(offer)

    offer.status = OfferStatus.ACCEPTED
    service_request.status = RequestStatus.IN_PROGRESS
    await session.execute(
        update(Offer)
        .where(
            Offer.request_id == service_request.id,
            Offer.id != offer.id,
            Offer.status == OfferStatus.PENDING,
        )
        .values(status=OfferStatus.REJECTED)
    )
    await session.commit()
    await session.refresh(offer)
    return offer


async def reject_offer(offer_id: UUID, user: User, session: AsyncSession) -> Offer:
    offer, service_request = await _lock_offer(offer_id, session)
    if service_request.customer_id != user.id:
        raise ForbiddenError("Это чужая заявка")
    _require_pending(offer)

    offer.status = OfferStatus.REJECTED
    await session.commit()
    await session.refresh(offer)
    return offer
