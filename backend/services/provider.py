from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from backend.models.provider import Provider
from backend.models.user import User
from backend.schemas.provider import ProviderCreate


async def create_provider(
    provider_data: ProviderCreate,
    current_user: User,
    session: AsyncSession,
) -> Provider:
    existing = await session.scalar(
        select(Provider).where(Provider.user_id == current_user.id)
    )

    if existing:
        raise ValueError("Профиль исполнителя уже существует")

    provider = Provider(
        user_id=current_user.id,
        description=provider_data.description,
    )

    session.add(provider)

    try:
        await session.commit()
        await session.refresh(provider)
    except IntegrityError:
        await session.rollback()
        raise ValueError("Профиль исполнителя уже существует")

    return provider
