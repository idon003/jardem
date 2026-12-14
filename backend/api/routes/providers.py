from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.auth import get_current_user
from backend.api.dependencies import get_session
from backend.models.user import User
from backend.schemas.provider import ProviderCreate, ProviderResponse, ProviderUpdate
from backend.services.provider import (
    create_provider,
    get_own_provider,
    get_provider,
    update_provider,
)

router = APIRouter(prefix="/providers", tags=["Providers"])


@router.post("", response_model=ProviderResponse, status_code=status.HTTP_201_CREATED)
async def register_provider(
    data: ProviderCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await create_provider(data, current_user, session)


@router.get("/me", response_model=ProviderResponse)
async def read_own_provider(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await get_own_provider(current_user, session)


@router.patch("/me", response_model=ProviderResponse)
async def update_own_provider(
    data: ProviderUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    return await update_provider(data, current_user, session)


@router.get("/{provider_id}", response_model=ProviderResponse)
async def read_provider(
    provider_id: UUID,
    session: AsyncSession = Depends(get_session),
):
    return await get_provider(provider_id, session)
