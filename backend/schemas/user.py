from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from backend.schemas.base import ORMReadSchema



class UserCreate(ORMReadSchema):
    phone_number: str = Field(min_length=9, max_length=16)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        if not value.startswith("+") or not value[1:].isdigit():
            raise ValueError("Phone must use international format, e.g. +77001234567")
        if not 8 <= len(value[1:]) <= 15 or value[1] == "0":
            raise ValueError("Invalid international phone number")
        return value


class UserUpdate(ORMReadSchema):
    phone_number: str | None = Field(default=None, min_length=9, max_length=16)
    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    password: str | None = Field(default=None, min_length=8, max_length=128)

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, value: str | None) -> str | None:
        if value is None:
            return value
        if not value.startswith("+") or not value[1:].isdigit():
            raise ValueError("Invalid phone number format")
        if not 8 <= len(value[1:]) <= 15 or value[1] == "0":
            raise ValueError("Invalid international phone number")
        return value


class UserResponse(ORMReadSchema):

    id: UUID
    phone_number: str
    first_name: str
    last_name: str
    is_active: bool
    created_at: datetime
