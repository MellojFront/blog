from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, EmailStr


class TagResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class UserBase(BaseModel):
    username: str = Field(min_length=1, max_length=12)
    email: EmailStr = Field(max_length=50)


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    image_file: str | None
    image_path: str


class PublicUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    username: str
    image_file: str | None
    image_path: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class PublicPostResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str
    date_posted: datetime
    author: PublicUserResponse | None
    tags: list[TagResponse]


class PostBase(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=1)


class PostCreate(PostBase):
    pass

class PostUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=100)
    content: str | None = Field(default=None, min_length=1)


class PostResponse(PostBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: UUID | None
    date_posted: datetime
    author: PublicUserResponse | None
    tags: list[TagResponse] = []
