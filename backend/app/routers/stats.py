from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.constants import POST_STATUSES
from app.database import get_db
from app.dependencies import get_current_user
from app.models.document import Document
from app.models.post import Post
from app.models.user import User
from app.schemas.stats import PortalOverview, UserStats

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/overview", response_model=PortalOverview)
def portal_overview(db: Session = Depends(get_db)):
    posts_by_status = {s: 0 for s in POST_STATUSES}
    rows = db.query(Post.status, func.count(Post.id)).group_by(Post.status).all()
    for st, cnt in rows:
        posts_by_status[st] = cnt
    return PortalOverview(
        users_total=db.query(User).count(),
        posts_total=db.query(Post).count(),
        documents_total=db.query(Document).count(),
        posts_by_status=posts_by_status,
    )


@router.get("/me", response_model=UserStats)
def my_stats(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    uid = current_user.id
    return UserStats(
        posts_total=db.query(Post).filter(Post.author_id == uid).count(),
        posts_new=db.query(Post).filter(Post.author_id == uid, Post.status == "new").count(),
        posts_in_progress=db.query(Post).filter(Post.author_id == uid, Post.status == "in_progress").count(),
        posts_done=db.query(Post).filter(Post.author_id == uid, Post.status == "done").count(),
        documents_total=db.query(Document).filter(Document.uploaded_by_id == uid).count(),
        documents_pending=db.query(Document)
        .filter(Document.uploaded_by_id == uid, Document.verification_status == "pending")
        .count(),
    )
