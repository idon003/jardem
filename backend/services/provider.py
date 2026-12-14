from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.exceptions.base import ConflictError, NotFoundError
from backend.models.provider import Provider
from backend.models.user import User
from backend.schemas.provider import ProviderCreate, ProviderUpdate


async def find_provider(user: User, session: AsyncSession) -> Provider | None:
    return await session.scalar(select(Provider).where(Provider.user_id == user.id))


async def get_own_provider(user: User, session: AsyncSession) -> Provider:
    provider = await find_provider(user, session)
    if provider is None:
        raise NotFoundError("Профиль исполнителя не найден")
    return provider


async def get_provider(provider_id: UUID, session: AsyncSession) -> Provider:
    provider = await session.get(Provider, provider_id)
    if provider is None:
        raise NotFoundError("Профиль исполнителя не найден")
    return provider


async def create_provider(
    data: ProviderCreate, user: User, session: AsyncSession
) -> Provider:
    provider = Provider(user_id=user.id, description=data.description)
    session.add(provider)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise ConflictError("Профиль исполнителя уже существует")
    await session.refresh(provider)
    return provider


async def update_provider(
    data: ProviderUpdate, user: User, session: AsyncSession
) -> Provider:
    provider = await get_own_provider(user, session)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(provider, key, value)
    await session.commit()
    await session.refresh(provider)
    return provider
