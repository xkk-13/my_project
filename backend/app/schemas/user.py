from pydantic import BaseModel, ConfigDict, Field
from typing import List


class UserResponse(BaseModel):
    id: int
    username: str
    name: str
    role: str
    email: str | None = None
    phone: str | None = None
    avatar: str | None = None
    status: int

    model_config = ConfigDict(from_attributes=True)


class UserProfileUpdateRequest(BaseModel):
    name: str | None = Field(None, max_length=50)
    email: str | None = Field(None, max_length=100)
    phone: str | None = Field(None, max_length=20)
    avatar: str | None = Field(None, max_length=255)


class PasswordUpdateRequest(BaseModel):
    old_password: str = Field(..., min_length=1, max_length=50)
    new_password: str = Field(..., min_length=6, max_length=50)


class UserAdminUpdateRequest(BaseModel):
    name: str | None = Field(None, max_length=50)
    role: str | None = Field(None, pattern="^(student|admin)$")
    status: int | None = Field(None, ge=0, le=1)
    email: str | None = Field(None, max_length=100)
    phone: str | None = Field(None, max_length=20)


class UserPageResponse(BaseModel):
    total: int
    page: int
    size: int
    items: List[UserResponse]
