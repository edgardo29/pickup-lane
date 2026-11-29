from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

REQUEST_MODEL_CONFIG = ConfigDict(extra="forbid")


# UserCreate defines the fields the client is allowed to send when creating a
# user record. Server-managed fields like timestamps and defaults stay out of
# the request body.
class UserCreate(BaseModel):
    model_config = REQUEST_MODEL_CONFIG

    auth_user_id: str | None
    email: str | None
    phone: str
    first_name: str
    last_name: str
    date_of_birth: date
    profile_photo_url: str | None = None
    home_city: str | None = None
    home_state: str | None = None


# UserRead defines the user shape returned by the API after reading or creating
# a record. from_attributes allows Pydantic to serialize directly from a
# SQLAlchemy model instance.
class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    auth_user_id: str | None
    role: str
    email: str | None
    email_verified_at: datetime | None
    phone: str | None
    first_name: str | None
    last_name: str | None
    date_of_birth: date | None
    profile_photo_url: str | None
    home_city: str | None
    home_state: str | None
    account_status: str
    hosting_status: str
    member_since: datetime
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None


class SelfUserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    role: str
    email: str | None
    email_verified_at: datetime | None
    phone: str | None
    first_name: str | None
    last_name: str | None
    date_of_birth: date | None
    profile_photo_url: str | None
    home_city: str | None
    home_state: str | None
    account_status: str
    hosting_status: str
    member_since: datetime


class AdminUserRead(UserRead):
    pass


# UserUpdate supports partial profile updates, so every field is optional and
# only provided values should be applied by the route.
class UserUpdate(BaseModel):
    model_config = REQUEST_MODEL_CONFIG

    phone: str | None = Field(default=None, max_length=30)
    first_name: str | None = Field(default=None, max_length=100)
    last_name: str | None = Field(default=None, max_length=100)
    date_of_birth: date | None = None
    home_city: str | None = Field(default=None, max_length=120)
    home_state: str | None = Field(default=None, max_length=120)

    @field_validator("first_name", "last_name")
    @classmethod
    def require_submitted_name(cls, value: str | None) -> str:
        if value is None or not value.strip():
            raise ValueError("Enter a nonblank name.")
        return value.strip()
