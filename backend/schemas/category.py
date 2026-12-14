from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, StringConstraints

from backend.schemas.base import Name, ORMReadSchema, PatchSchema

Slug = Annotated[str, StringConstraints(max_length=100, pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")]


class CategoryCreate(BaseModel):
    name: Name
    slug: Slug


class CategoryUpdate(PatchSchema):
    name: Name | None = None
    slug: Slug | None = None
    is_active: bool | None = None


class CategoryResponse(ORMReadSchema):
    id: UUID
    name: str
    slug: str
    is_active: bool
    created_at: datetime
