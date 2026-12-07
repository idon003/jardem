from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field

from backend.models.offer import OfferStatus
from backend.schemas.base import ORMReadSchema


class OfferCreate(BaseModel):
    proposed_price: Decimal = Field(gt=0)
    comment: str | None = None


class OfferResponse(ORMReadSchema):
    id: UUID
    request_id: UUID
    provider_id: UUID

    proposed_price: Decimal
    comment: str | None

    status: OfferStatus

    created_at: datetime
    updated_at: datetime
