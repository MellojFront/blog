from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload, selectinload

from database import get_db
from models import Post
from schemas import PublicPostResponse

router = APIRouter(prefix="/posts", tags=["Posts"])


@router.get("/health", description="Проверить API")
def get_health():
    return {"msg": "ok!"}


@router.get(
    "/{post_id}", response_model=PublicPostResponse, summary="Получить статью по ID"
)
def get_post_by_id(post_id: int, db: Session = Depends(get_db)):
    post = (
        db.query(Post)
        .options(
            joinedload(Post.author),
            selectinload(Post.tags),
        )
        .filter(Post.id == post_id)
        .first()
    )

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Статья не найдена",
        )
    return post