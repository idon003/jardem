from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.auth import require_admin
from backend.api.dependencies import get_session
from backend.models.category import Category
from backend.schemas.category import CategoryCreate, CategoryResponse, CategoryUpdate
from backend.services.catalog import create_item, list_active, update_item

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=list[CategoryResponse])
async def list_categories(session: AsyncSession = Depends(get_session)):
    return await list_active(Category, session)


@router.post(
    "",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
async def create_category(data: CategoryCreate, session: AsyncSession = Depends(get_session)):
    return await create_item(Category, data, session)


@router.patch(
    "/{item_id}",
    response_model=CategoryResponse,
    dependencies=[Depends(require_admin)],
)
async def update_category(
    item_id: UUID,
    data: CategoryUpdate,
    session: AsyncSession = Depends(get_session),
):
    return await update_item(Category, item_id, data, session)
