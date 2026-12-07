from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field

from backend.models.request import RequestStatus
from backend.schemas.base import ORMReadSchema


class ServiceRequestCreate(BaseModel):
    category_id: UUID
    city_id: UUID

    title: str = Field(min_length=1, max_length=150)
    description: str = Field(min_length=1)

    budget: Decimal = Field(ge=0)


class ServiceRequestUpdate(BaseModel):
    category_id: UUID | None = None
    city_id: UUID | None = None

    title: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = Field(default=None, min_length=1)
    budget: Decimal | None = Field(default=None, ge=0)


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
