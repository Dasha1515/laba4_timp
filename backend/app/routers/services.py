from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.service import Service
from app.schemas.service import ServicePublic

router = APIRouter(prefix="/services", tags=["services"])


@router.get("", response_model=list[ServicePublic])
def list_services(db: Session = Depends(get_db)):
    return db.query(Service).order_by(Service.id).all()
