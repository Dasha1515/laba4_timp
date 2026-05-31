from pydantic import BaseModel


class UserStats(BaseModel):
    posts_total: int
    posts_new: int
    posts_in_progress: int
    posts_done: int
    documents_total: int
    documents_pending: int


class PortalOverview(BaseModel):
    users_total: int
    posts_total: int
    documents_total: int
    posts_by_status: dict[str, int]
