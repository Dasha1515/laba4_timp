from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.constants import POST_STATUSES, SERVICE_TYPES
from app.errors_ru import INVALID_SERVICE_TYPE, INVALID_STATUS


class PostCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1)
    service_type: str = Field(default="passport")


class PostUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    content: Optional[str] = Field(default=None, min_length=1)
    service_type: Optional[str] = None


class PostStatusUpdate(BaseModel):
    status: str = Field(description="new | in_progress | done")


class AuthorBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str


class PostPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str
    service_type: str
    status: str
    author_id: int
    author: AuthorBrief
    created_at: datetime
    updated_at: datetime


def validate_service_type(value: str) -> str:
    if value not in SERVICE_TYPES:
        raise ValueError(INVALID_SERVICE_TYPE)
    return value


def validate_status(value: str) -> str:
    if value not in POST_STATUSES:
        raise ValueError(INVALID_STATUS)
    return value


class PostListResponse(BaseModel):
    items: list[PostPublic]
    total: int
    page: int
    page_size: int
    pages: int
