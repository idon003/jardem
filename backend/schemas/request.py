from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel

from backend.models.request import RequestStatus
from backend.schemas.base import (
    Budget,
    LongText,
    ORMReadSchema,
    PatchSchema,
    Title,
)


class ServiceRequestCreate(BaseModel):
    category_id: UUID
    city_id: UUID

    title: Title
    description: LongText

    budget: Budget


class ServiceRequestUpdate(PatchSchema):
    category_id: UUID | None = None
    city_id: UUID | None = None

    title: Title | None = None
    description: LongText | None = None
    budget: Budget | None = None


class ServiceRequestResponse(ORMReadSchema):
    id: UUID
    customer_id: UUID
    category_id: UUID
    city_id: UUID

    title: str
    description: str
    budget: Decimal

    status: RequestStatus

    created_at: datetime
    updated_at: datetime
