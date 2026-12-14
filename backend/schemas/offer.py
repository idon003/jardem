from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field

from backend.models.offer import OfferStatus
from backend.schemas.base import ORMReadSchema, PatchSchema, Price


class OfferCreate(BaseModel):
    proposed_price: Price
    comment: str | None = Field(default=None, max_length=1000)


class OfferUpdate(PatchSchema):
    nullable_fields = frozenset({"comment"})

    proposed_price: Price | None = None
    comment: str | None = Field(default=None, max_length=1000)


class OfferResponse(ORMReadSchema):
    id: UUID
    request_id: UUID
    provider_id: UUID

    proposed_price: Decimal
    comment: str | None

    status: OfferStatus

    created_at: datetime
    updated_at: datetime
