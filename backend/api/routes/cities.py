from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.auth import require_admin
from backend.api.dependencies import get_session
from backend.models.city import City
from backend.schemas.city import CityCreate, CityResponse, CityUpdate
from backend.services.catalog import create_item, list_active, update_item

router = APIRouter(prefix="/cities", tags=["Cities"])


@router.get("", response_model=list[CityResponse])
async def list_cities(session: AsyncSession = Depends(get_session)):
    return await list_active(City, session)


@router.post(
    "",
    response_model=CityResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
async def create_city(data: CityCreate, session: AsyncSession = Depends(get_session)):
    return await create_item(City, data, session)


@router.patch(
    "/{item_id}",
    response_model=CityResponse,
    dependencies=[Depends(require_admin)],
)
async def update_city(
    item_id: UUID,
    data: CityUpdate,
    session: AsyncSession = Depends(get_session),
):
    return await update_item(City, item_id, data, session)
