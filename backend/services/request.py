from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.category import Category
from backend.models.city import City
from backend.models.request import ServiceRequest, RequestStatus
from backend.models.user import User
from backend.schemas.request import ServiceRequestCreate


async def create_request(
    request_data: ServiceRequestCreate,
    customer: User,
    session: AsyncSession,
) -> ServiceRequest:
    category = await session.scalar(
        select(Category).where(
            Category.id == request_data.category_id,
            Category.is_active.is_(True),
        )
    )

    if category is None:
        raise ValueError("Категория не найдена или неактивна")

    city = await session.scalar(
        select(City).where(
            City.id == request_data.city_id,
            City.is_active.is_(True),
        )
    )

    if city is None:
        raise ValueError("Город не найден или неактивен")

    service_request = ServiceRequest(
        customer_id=customer.id,
        category_id=request_data.category_id,
        city_id=request_data.city_id,
        title=request_data.title,
        description=request_data.description,
        budget=request_data.budget,
    )

    session.add(service_request)
    await session.commit()
    await session.refresh(service_request)

    return service_request


async def get_open_requests(
    session: AsyncSession,
    limit: int = 20,
    offset: int = 0,
) -> list[ServiceRequest]:
    result = await session.scalars(
        select(ServiceRequest)
        .where(ServiceRequest.status == RequestStatus.OPEN)
        .order_by(ServiceRequest.created_at.desc())
        .limit(limit)
        .offset(offset)
    )

    return list(result.all())


async def get_request_by_id(
    request_id: UUID,
    session: AsyncSession,
) -> ServiceRequest | None:
    return await session.scalar(
        select(ServiceRequest).where(ServiceRequest.id == request_id)
    )
