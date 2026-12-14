from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.dependencies import get_session
from backend.exceptions.user import UserAlreadyExistsError
from backend.schemas.user import UserCreate, UserLogin, TokenResponse, UserResponse
from backend.services.auth import authenticate_user
from backend.services.user import create_user
from backend.core.security import create_access_token

router = APIRouter(tags=["Authentication"])


@router.post("/register", status_code=201, response_model=UserResponse)
async def register_user(
    user_data: UserCreate,
    session: AsyncSession = Depends(get_session),
):
    try:
        return await create_user(user_data, session)
    except UserAlreadyExistsError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.post("/login", response_model=TokenResponse)
async def login(
    user_data: UserLogin,
    session: AsyncSession = Depends(get_session),
):
    user = await authenticate_user(user_data, session)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Неверный номер телефона или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(user.id)
    return TokenResponse(access_token=access_token)
