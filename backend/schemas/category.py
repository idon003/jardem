from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from backend.schemas.base import ORMReadSchema


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    slug: str = Field(min_length=1, max_length=100)


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    slug: str | None = Field(default=None, min_length=1, max_length=100)
    is_active: bool | None = None


class CategoryResponse(ORMReadSchema):
    id: UUID
    name: str
    slug: str
    is_active: bool
    created_at: datetime
