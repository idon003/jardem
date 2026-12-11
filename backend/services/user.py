from backend.schemas.user import UserCreate, UserLogin, UserUpdate
from backend.models.user import User
from sqlalchemy.ext.asyncio import AsyncSession
from backend.core.security import hash_password, verify_password
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from backend.exceptions.user import UserAlreadyExistsError


async def get_user_by_phone_number(
    phone_number: str, session: AsyncSession
) -> User | None:
    stmt = select(User).where(User.phone_number == phone_number)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    return user


def create_user_instance(user_data: UserCreate) -> User:
    user_dict = user_data.model_dump()
    password = user_dict.pop("password")
    hashed_password = hash_password(password)

    return User(**user_dict, hashed_password=hashed_password)


async def create_user(user_data: UserCreate, session: AsyncSession) -> User:
    existing_user = await get_user_by_phone_number(user_data.phone_number, session)
    if existing_user:
        raise UserAlreadyExistsError("Такой пользователь уже существует.")
    user_instance = create_user_instance(user_data)
    session.add(user_instance)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise UserAlreadyExistsError("Такой пользователь уже существует.")
    await session.refresh(user_instance)
    return user_instance


async def update_user(user: User, user_data: UserUpdate, session: AsyncSession) -> User:
    user_dict = user_data.model_dump(exclude_unset=True)
    if "password" in user_dict:
        password = user_dict.pop("password")
        hashed_password = hash_password(password)
        user.hashed_password = hashed_password
    if "phone_number" in user_dict:
        existing_user = await get_user_by_phone_number(
            user_dict["phone_number"], session
        )
        if existing_user and existing_user.id != user.id:
            raise UserAlreadyExistsError("Такой пользователь уже существует.")
    for key, value in user_dict.items():
        setattr(user, key, value)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise UserAlreadyExistsError("Такой пользователь уже существует.")
    await session.refresh(user)
    return user
