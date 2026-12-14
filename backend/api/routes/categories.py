from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.dependencies import get_session
from backend.models.category import Category
from backend.schemas.category import CategoryCreate, CategoryResponse

from sqlalchemy import select

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.post(
    "",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_category(
    category_data: CategoryCreate,
    session: AsyncSession = Depends(get_session),
):
    existing = await session.scalar(
        select(Category).where(Category.slug == category_data.slug)
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Категория с таким slug уже существует",
        )

    category = Category(**category_data.model_dump())

    session.add(category)

    await session.commit()
    await session.refresh(category)

    return category