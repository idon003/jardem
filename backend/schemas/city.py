from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from backend.schemas.base import Name, ORMReadSchema, PatchSchema


class CityCreate(BaseModel):
    name: Name


class CityUpdate(PatchSchema):
    name: Name | None = None
    is_active: bool | None = None


class CityResponse(ORMReadSchema):
    id: UUID
    name: str
    is_active: bool
    created_at: datetime
