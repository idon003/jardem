from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.auth import get_current_user
from backend.api.dependencies import get_session
from backend.models.user import User
from backend.schemas.provider import ProviderCreate, ProviderResponse
from backend.services.provider import create_provider

router = APIRouter(prefix="/providers", tags=["Providers"])


@router.post(
    "",
    response_model=ProviderResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_provider(
    provider_data: ProviderCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    try:
        return await create_provider(provider_data, current_user, session)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e),
        )
