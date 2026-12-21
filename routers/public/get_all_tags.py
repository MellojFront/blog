from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models import Tag
from schemas import TagResponse

router = APIRouter(prefix="/tags", tags=["Tags"]) 

@router.get(
        "/",
        response_model=list[TagResponse],
        summary="Получить все используемые теги"
        )
def post(db: Session = Depends(get_db)):
    return db.query(Tag).order_by(Tag.name).all()