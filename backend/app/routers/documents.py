import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.constants import DOC_TYPES
from app.database import get_db
from app.dependencies import get_current_user
from app.errors_ru import (
    DOC_DELETE_DENIED,
    DOC_VERIFY_DENIED,
    DOC_VERIFY_STATUS,
    DOCUMENT_NOT_FOUND,
    INVALID_DOC_TYPE,
    POST_ACCESS_DENIED,
    POST_NOT_FOUND,
)
from app.models.document import Document
from app.models.post import Post
from app.models.user import User
from app.schemas.document import DocumentCreate, DocumentPublic, DocumentVerify

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/posts/{post_id}/documents", tags=["documents"])


def _get_post_or_404(post_id: int, db: Session) -> Post:
    post = db.query(Post).filter(Post.id == post_id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=POST_NOT_FOUND)
    return post


def _get_owned_post(post_id: int, db: Session, user: User) -> Post:
    post = _get_post_or_404(post_id, db)
    if post.author_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=POST_ACCESS_DENIED)
    return post


@router.get("", response_model=list[DocumentPublic])
def list_documents(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _get_post_or_404(post_id, db)
    return (
        db.query(Document)
        .options(joinedload(Document.uploaded_by))
        .filter(Document.post_id == post_id)
        .order_by(Document.created_at.asc())
        .all()
    )


@router.get("/{document_id}", response_model=DocumentPublic)
def get_document(
    post_id: int,
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _get_post_or_404(post_id, db)
    doc = (
        db.query(Document)
        .options(joinedload(Document.uploaded_by))
        .filter(Document.id == document_id, Document.post_id == post_id)
        .first()
    )
    if doc is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=DOCUMENT_NOT_FOUND)
    return doc


@router.post("", response_model=DocumentPublic, status_code=status.HTTP_201_CREATED)
def upload_document(
    post_id: int,
    payload: DocumentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _get_owned_post(post_id, db, current_user)
    if payload.doc_type not in DOC_TYPES:
        raise HTTPException(status_code=400, detail=INVALID_DOC_TYPE)
    doc = Document(
        post_id=post_id,
        uploaded_by_id=current_user.id,
        doc_type=payload.doc_type,
        title=payload.title,
        file_name=payload.file_name or f"{payload.doc_type}.pdf",
        verification_status="pending",
    )
    db.add(doc)
    db.commit()
    doc = (
        db.query(Document)
        .options(joinedload(Document.uploaded_by))
        .filter(Document.id == doc.id)
        .first()
    )
    logger.info("Document %s attached to post %s", doc.id, post_id)
    return doc


@router.patch("/{document_id}/verify", response_model=DocumentPublic)
def verify_document(
    post_id: int,
    document_id: int,
    payload: DocumentVerify,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    post = _get_post_or_404(post_id, db)
    if post.author_id == current_user.id:
        raise HTTPException(
            status_code=403,
            detail=DOC_VERIFY_DENIED,
        )
    if payload.verification_status not in ("verified", "rejected"):
        raise HTTPException(status_code=400, detail=DOC_VERIFY_STATUS)
    doc = (
        db.query(Document)
        .options(joinedload(Document.uploaded_by))
        .filter(Document.id == document_id, Document.post_id == post_id)
        .first()
    )
    if doc is None:
        raise HTTPException(status_code=404, detail=DOCUMENT_NOT_FOUND)
    doc.verification_status = payload.verification_status
    doc.officer_note = payload.officer_note
    db.commit()
    db.refresh(doc)
    return doc


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    post_id: int,
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _get_owned_post(post_id, db, current_user)
    doc = db.query(Document).filter(Document.id == document_id, Document.post_id == post_id).first()
    if doc is None:
        raise HTTPException(status_code=404, detail=DOCUMENT_NOT_FOUND)
    if doc.uploaded_by_id != current_user.id:
        raise HTTPException(status_code=403, detail=DOC_DELETE_DENIED)
    db.delete(doc)
    db.commit()
