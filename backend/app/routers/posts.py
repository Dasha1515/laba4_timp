from __future__ import annotations

import logging
import math
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.constants import POST_STATUSES, SERVICE_TYPES
from app.database import get_db
from app.dependencies import get_current_user
from app.errors_ru import (
    INVALID_SERVICE_FILTER,
    INVALID_STATUS_FILTER,
    POST_DELETE_DENIED,
    POST_EDIT_DENIED,
    POST_NOT_FOUND,
    POST_STATUS_DENIED,
)
from app.models.post import Post
from app.models.service import Service
from app.models.status_history import StatusHistory
from app.models.user import User
from app.schemas.status_history import StatusHistoryPublic
from app.services.status_log import log_status_change
from app.schemas.post import (
    PostCreate,
    PostListResponse,
    PostPublic,
    PostStatusUpdate,
    PostUpdate,
    validate_service_type,
    validate_status,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/posts", tags=["posts"])


def _get_post_or_404(post_id: int, db: Session) -> Post:
    post = db.query(Post).options(joinedload(Post.author)).filter(Post.id == post_id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=POST_NOT_FOUND)
    return post


@router.get("", response_model=PostListResponse)
def list_posts(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    search: Optional[str] = None,
    status: Optional[str] = None,
    service_type: Optional[str] = None,
    mine_only: bool = Query(False, description="Только обращения текущего пользователя"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Post).options(joinedload(Post.author))
    if mine_only:
        query = query.filter(Post.author_id == current_user.id)
    if search:
        pattern = f"%{search}%"
        query = query.filter(or_(Post.title.ilike(pattern), Post.content.ilike(pattern)))
    if status is not None:
        if status not in POST_STATUSES:
            raise HTTPException(status_code=400, detail=INVALID_STATUS_FILTER)
        query = query.filter(Post.status == status)
    if service_type is not None:
        if service_type not in SERVICE_TYPES:
            raise HTTPException(status_code=400, detail=INVALID_SERVICE_FILTER)
        query = query.filter(Post.service_type == service_type)
    total = query.count()
    items = (
        query.order_by(Post.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    pages = max(1, math.ceil(total / page_size)) if total else 1
    return PostListResponse(items=items, total=total, page=page, page_size=page_size, pages=pages)


@router.get("/{post_id}", response_model=PostPublic)
def get_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return _get_post_or_404(post_id, db)


@router.post("", response_model=PostPublic, status_code=status.HTTP_201_CREATED)
def create_post(
    payload: PostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        service_type = validate_service_type(payload.service_type)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    service = db.query(Service).filter(Service.code == service_type).first()
    post = Post(
        title=payload.title,
        content=payload.content,
        author_id=current_user.id,
        service_type=service_type,
        service_id=service.id if service else None,
        status="new",
    )
    db.add(post)
    db.commit()
    post = db.query(Post).options(joinedload(Post.author)).filter(Post.id == post.id).first()
    logger.info("Post created id=%s by user=%s", post.id, current_user.username)
    return post


@router.put("/{post_id}", response_model=PostPublic)
def update_post(
    post_id: int,
    payload: PostUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    post = db.query(Post).options(joinedload(Post.author)).filter(Post.id == post_id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=POST_NOT_FOUND)
    if post.author_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=POST_EDIT_DENIED)
    if payload.title is not None:
        post.title = payload.title
    if payload.content is not None:
        post.content = payload.content
    if payload.service_type is not None:
        try:
            post.service_type = validate_service_type(payload.service_type)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))
    db.commit()
    db.refresh(post)
    return post


@router.patch("/{post_id}/status", response_model=PostPublic)
def update_post_status(
    post_id: int,
    payload: PostStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    post = db.query(Post).options(joinedload(Post.author)).filter(Post.id == post_id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=POST_NOT_FOUND)
    if post.author_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=POST_STATUS_DENIED)
    try:
        new_status = validate_status(payload.status)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    old_status = post.status
    post.status = new_status
    log_status_change(db, post.id, old_status, new_status, current_user.id)
    db.commit()
    db.refresh(post)
    logger.info("Post %s status -> %s", post_id, post.status)
    return post


@router.get("/{post_id}/history", response_model=list[StatusHistoryPublic])
def get_post_history(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _get_post_or_404(post_id, db)
    return (
        db.query(StatusHistory)
        .options(joinedload(StatusHistory.changed_by))
        .filter(StatusHistory.post_id == post_id)
        .order_by(StatusHistory.created_at.asc())
        .all()
    )


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    post = db.query(Post).filter(Post.id == post_id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=POST_NOT_FOUND)
    if post.author_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=POST_DELETE_DENIED)
    db.delete(post)
    db.commit()
    logger.info("Post deleted id=%s", post_id)
