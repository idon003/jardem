from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field

from backend.schemas.base import ORMReadSchema, PatchSchema


class ProviderCreate(BaseModel):
    description: str | None = Field(default=None, max_length=500)


class ProviderUpdate(PatchSchema):
    nullable_fields = frozenset({"description"})

    description: str | None = Field(default=None, max_length=500)


class ProviderResponse(ORMReadSchema):
    id: UUID
    user_id: UUID
    rating: Decimal | None
    completed_requests: int
    description: str | None
    is_verified: bool
    created_at: datetime
