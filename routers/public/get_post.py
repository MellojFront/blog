from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload, selectinload

from database import get_db
from models import Post
from schemas import PostResponse

router = APIRouter(prefix="/posts", tags=["Posts"]) # Нужно убирать иначе не увижу документацию - include_in_schema=False

@router.get("/health")
def health():
    return {"msg": "ok!"}


@router.get(
        "/{post_id}",
        response_model=PostResponse,
        summary="Получить статью по ID"
        )
def post(post_id: int, db: Session = Depends(get_db)):
    post = (
        db.query(Post).options(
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