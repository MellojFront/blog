from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

import models
from database import get_db
from services.auth import get_current_user
from services.tags import get_or_create_tags
from templating import tmpl_engine
from utils import render_markdown

router = APIRouter(include_in_schema=False)
templates = tmpl_engine()


# Создание поста
@router.post("/posts")
def create_post(
    db: Annotated[Session, Depends(get_db)],
    title: Annotated[str, Form()],
    content: Annotated[str, Form(...)],
    current_user: Annotated[models.User, Depends(get_current_user)],
    tags: Annotated[str, Form()] = "",
):
    tags_objs = get_or_create_tags(db, tags)

    new_post = models.Post(
        title=title,
        content=content,
        user_id=current_user.id,
        tags=tags_objs,
    )
    db.add(new_post)
    db.commit()
    return RedirectResponse(url="/posts", status_code=303)


# Редактирование поста
@router.post("/posts/{post_id}/edit")
def edit_post(
    post_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[models.User, Depends(get_current_user)],
    title: str = Form(...),
    content: str = Form(...),
    tags: str = Form(""),
):
    post = db.scalars(
        select(models.Post)
        .options(selectinload(models.Post.tags))
        .where(models.Post.id == post_id)
    ).first()

    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not Found"
        )

    if post.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
        )

    post.title = title
    post.content = content
    post.tags = get_or_create_tags(db, tags)

    db.commit()
    return RedirectResponse(url=f"/posts/{post_id}", status_code=303)


# Удаление поста
@router.post("/posts/{post_id}/delete")
def delete_post(
    post_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[models.User, Depends(get_current_user)],
):
    post = db.scalars(select(models.Post).where(models.Post.id == post_id)).first()
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not Found"
        )

    if post.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
        )

    db.delete(post)
    db.commit()
    return RedirectResponse(url="/posts", status_code=303)


# кнопка предпросмотр MD
@router.post("/preview")
def preview_markdown(content: Annotated[str, Form()]):
    return HTMLResponse(content=str(render_markdown(content)))
