from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from backend.schemas.base import ORMReadSchema


class CityCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class CityUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    is_active: bool | None = None


class CityResponse(ORMReadSchema):
    id: UUID
    name: str
    is_active: bool
    created_at: datetime
