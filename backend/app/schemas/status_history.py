from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.schemas.post import AuthorBrief


class StatusHistoryPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    post_id: int
    old_status: str
    new_status: str
    changed_by_id: Optional[int]
    changed_by: Optional[AuthorBrief] = None
    created_at: datetime
