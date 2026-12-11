from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator, model_validator

from backend.schemas.base import ORMReadSchema
from backend.schemas.validators import (
    validate_names,
    validate_password,
    validate_phone_number,
)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    phone_number: str = Field(min_length=9, max_length=32)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        return validate_phone_number(value)

    @field_validator("first_name", "last_name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        return validate_names(value)

    @field_validator("password")
    @classmethod
    def validate_user_password(cls, value: str) -> str:
        return validate_password(value)


class UserUpdate(BaseModel):
    phone_number: str | None = Field(default=None, min_length=9, max_length=32)
    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    password: str | None = Field(default=None, min_length=8, max_length=128)

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return validate_phone_number(value)

    @field_validator("first_name", "last_name")
    @classmethod
    def validate_name(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return validate_names(value)

    @field_validator("password")
    @classmethod
    def validate_user_password(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return validate_password(value)

    @model_validator(mode="after")
    def validate_not_null(self):
        fields = (
            "phone_number",
            "first_name",
            "last_name",
            "password",
        )

        for field in fields:
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")

        return self


class UserResponse(ORMReadSchema):

    id: UUID
    phone_number: str
    first_name: str
    last_name: str
    is_active: bool
    created_at: datetime


class UserLogin(BaseModel):
    phone_number: str = Field(min_length=9, max_length=32)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        return validate_phone_number(value)
