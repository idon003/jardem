"""Categories and cities: reference data managed by administrators."""

from uuid import UUID

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.exceptions.base import ConflictError, NotFoundError
from backend.models.category import Category
from backend.models.city import City

CatalogModel = type[Category] | type[City]


async def list_active(model: CatalogModel, session: AsyncSession) -> list:
    result = await session.scalars(
        select(model).where(model.is_active.is_(True)).order_by(model.name)
    )
    return list(result.all())


async def _save(item: Category | City, session: AsyncSession) -> None:
    # The unique constraint is the only duplicate check: it cannot be raced.
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise ConflictError("Такая запись уже существует")
    await session.refresh(item)


async def create_item(model: CatalogModel, data: BaseModel, session: AsyncSession):
    item = model(**data.model_dump())
    session.add(item)
    await _save(item, session)
    return item


async def update_item(
    model: CatalogModel, item_id: UUID, data: BaseModel, session: AsyncSession
):
    item = await session.get(model, item_id)
    if item is None:
        raise NotFoundError("Запись не найдена")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(item, key, value)
    await _save(item, session)
    return item
