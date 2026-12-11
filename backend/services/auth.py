from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.security import verify_password
from backend.models.user import User
from backend.schemas.user import UserLogin


async def authenticate_user(user_data: UserLogin, session: AsyncSession) -> User | None:
    result = await session.execute(
        select(User).where(User.phone_number == user_data.phone_number)
    )

    user = result.scalar_one_or_none()
    if user is None:
        return None
    if not verify_password(user_data.password, user.hashed_password):
        return None
    if not user.is_active:
        return None

    return user
