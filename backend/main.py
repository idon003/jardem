from fastapi import FastAPI, Depends, HTTPException

from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.auth import get_current_user
from backend.api.dependencies import get_session
from backend.exceptions.user import UserAlreadyExistsError
from backend.models.user import User
from backend.schemas.user import UserCreate, UserResponse, UserUpdate
from backend.services.user import create_user, update_user
from backend.schemas.user import UserLogin, TokenResponse
from backend.services.auth import authenticate_user
from backend.core.security import create_access_token

app = FastAPI()


@app.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@app.post("/register", status_code=201, response_model=UserResponse)
async def register_user(
    user_data: UserCreate, session: AsyncSession = Depends(get_session)
):
    try:
        user = await create_user(user_data, session)
        return user
    except UserAlreadyExistsError as e:
        raise HTTPException(status_code=409, detail=str(e))


@app.post("/login", response_model=TokenResponse)
async def login(user_data: UserLogin, session: AsyncSession = Depends(get_session)):
    user = await authenticate_user(user_data, session)
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Неверный номер телефона или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(user.id)
    return TokenResponse(access_token=access_token)


@app.patch("/me", response_model=UserResponse)
async def update_me(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    try:
        updated_user = await update_user(current_user, user_data, session)
        return updated_user
    except UserAlreadyExistsError as e:
        raise HTTPException(status_code=409, detail=str(e))