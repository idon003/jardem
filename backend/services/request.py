from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from backend.exceptions.base import ConflictError, ForbiddenError, NotFoundError
from backend.models.category import Category
from backend.models.city import City
from backend.models.offer import Offer, OfferStatus
from backend.models.provider import Provider
from backend.models.request import RequestStatus, ServiceRequest
from backend.models.user import User
from backend.schemas.request import ServiceRequestCreate, ServiceRequestUpdate


async def lock_request(request_id: UUID, session: AsyncSession) -> ServiceRequest:
    """Load a request with a row lock held until the transaction ends.

    Every operation that changes a request or its offers takes this lock first,
    so status checks cannot be invalidated by a concurrent transaction.
    """
    service_request = await session.scalar(
        select(ServiceRequest)
        .where(ServiceRequest.id == request_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if service_request is None:
        raise NotFoundError("Заявка не найдена")
    return service_request


async def _lock_own_request(
    request_id: UUID,
    customer: User,
    required_status: RequestStatus,
    session: AsyncSession,
) -> ServiceRequest:
    service_request = await lock_request(request_id, session)
    if service_request.customer_id != customer.id:
        raise ForbiddenError("Это чужая заявка")
    if service_request.status != required_status:
        raise ConflictError("Действие недоступно для заявки в этом статусе")
    return service_request


async def _check_catalog(
    category_id: UUID | None, city_id: UUID | None, session: AsyncSession
) -> None:
    if category_id is not None:
        category = await session.get(Category, category_id)
        if category is None or not category.is_active:
            raise NotFoundError("Категория не найдена или неактивна")
    if city_id is not None:
        city = await session.get(City, city_id)
        if city is None or not city.is_active:
            raise NotFoundError("Город не найден или неактивен")


async def create_request(
    data: ServiceRequestCreate, customer: User, session: AsyncSession
) -> ServiceRequest:
    await _check_catalog(data.category_id, data.city_id, session)

    service_request = ServiceRequest(customer_id=customer.id, **data.model_dump())
    session.add(service_request)
    await session.commit()
    await session.refresh(service_request)
    return service_request


async def list_requests(
    session: AsyncSession,
    *,
    limit: int,
    offset: int,
    status: RequestStatus | None = None,
    customer_id: UUID | None = None,
    category_id: UUID | None = None,
    city_id: UUID | None = None,
) -> list[ServiceRequest]:
    filters = {
        ServiceRequest.status: status,
        ServiceRequest.customer_id: customer_id,
        ServiceRequest.category_id: category_id,
        ServiceRequest.city_id: city_id,
    }
    query = select(ServiceRequest)
    for column, value in filters.items():
        if value is not None:
            query = query.where(column == value)

    result = await session.scalars(
        # The id makes the order stable, so pages do not overlap.
        query.order_by(ServiceRequest.created_at.desc(), ServiceRequest.id)
        .limit(limit)
        .offset(offset)
    )
    return list(result.all())


async def get_request(request_id: UUID, session: AsyncSession) -> ServiceRequest:
    service_request = await session.get(ServiceRequest, request_id)
    if service_request is None:
        raise NotFoundError("Заявка не найдена")
    return service_request


async def update_request(
    request_id: UUID,
    data: ServiceRequestUpdate,
    customer: User,
    session: AsyncSession,
) -> ServiceRequest:
    service_request = await _lock_own_request(
        request_id, customer, RequestStatus.OPEN, session
    )
    await _check_catalog(data.category_id, data.city_id, session)

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(service_request, key, value)
    await session.commit()
    await session.refresh(service_request)
    return service_request


async def cancel_request(
    request_id: UUID, customer: User, session: AsyncSession
) -> ServiceRequest:
    service_request = await _lock_own_request(
        request_id, customer, RequestStatus.OPEN, session
    )
    service_request.status = RequestStatus.CANCELLED
    await session.execute(
        update(Offer)
        .where(Offer.request_id == request_id, Offer.status == OfferStatus.PENDING)
        .values(status=OfferStatus.REJECTED)
    )
    await session.commit()
    await session.refresh(service_request)
    return service_request


async def complete_request(
    request_id: UUID, customer: User, session: AsyncSession
) -> ServiceRequest:
    service_request = await _lock_own_request(
        request_id, customer, RequestStatus.IN_PROGRESS, session
    )
    service_request.status = RequestStatus.COMPLETED

    accepted_provider = select(Offer.provider_id).where(
        Offer.request_id == request_id, Offer.status == OfferStatus.ACCEPTED
    )
    # Incremented in SQL: a read-then-write in Python could lose an update when
    # two requests of the same provider are completed at the same time.
    await session.execute(
        update(Provider)
        .where(Provider.id == accepted_provider.scalar_subquery())
        .values(completed_requests=Provider.completed_requests + 1)
    )
    await session.commit()
    await session.refresh(service_request)
    return service_request
