from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.post import AuthorBrief


class DocumentCreate(BaseModel):
    doc_type: str = Field(description="passport_scan | application_form | registration_doc | photo | other")
    title: str = Field(min_length=1, max_length=200)
    file_name: str = Field(default="", max_length=255)


class DocumentVerify(BaseModel):
    verification_status: str = Field(description="verified | rejected")
    officer_note: Optional[str] = None


class DocumentPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    post_id: int
    uploaded_by_id: int
    doc_type: str
    title: str
    file_name: str
    verification_status: str
    officer_note: Optional[str]
    uploaded_by: AuthorBrief
    created_at: datetime
