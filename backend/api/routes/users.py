
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.auth import get_current_user
from backend.api.dependencies import get_session
from backend.exceptions.user import UserAlreadyExistsError
from backend.models.user import User
from backend.schemas.user import UserResponse, UserUpdate
from backend.services.user import update_user

router = APIRouter(tags=["Users"])


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: User = Depends(get_current_user),
):
    return current_user


@router.patch("/me", response_model=UserResponse)
async def update_me(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    try:
        return await update_user(current_user, user_data, session)
    except UserAlreadyExistsError as e:
        raise HTTPException(status_code=409, detail=str(e))
