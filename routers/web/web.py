import models

from fastapi import APIRouter, Depends, Request, HTTPException, status
from typing import Annotated
from collections import Counter

from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select


from database import get_db
from templating import tmpl_engine

router = APIRouter(include_in_schema=False)
templates = tmpl_engine()


# 1. Главная страница (последние 2 поста)
@router.get("/", name="home")
def home(request: Request, db: Annotated[Session, Depends(get_db)]):
    posts = db.scalars(
        select(models.Post)
        .options(selectinload(models.Post.tags))
        .order_by(models.Post.id.desc())
        .limit(2)
    ).all()
    return templates.TemplateResponse(
        request, "index.html", {"title": "Home", "latest_post": posts}
    )


# 2. Страница всех постов с поиском и фильтром по тегам
@router.get("/posts")
def posts_index(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    tag: str | None = None,
    q: str | None = None,
):
    posts = db.scalars(
        select(models.Post)
        .options(selectinload(models.Post.tags), selectinload(models.Post.author))
        .order_by(models.Post.id.desc())
    ).all()
    all_tags = db.scalars(select(models.Tag)).all()

    tag_counts = dict(
        sorted(Counter(t.name for post in posts for t in post.tags).items())
    )

    filter_posts = posts
    if tag:
        filter_posts = [p for p in filter_posts if any(t.name == tag for t in p.tags)]
    if q:
        q_lower = q.lower()
        filter_posts = [
            p
            for p in filter_posts
            if q_lower in p.title.lower() or q_lower in p.content.lower()
        ]

    return templates.TemplateResponse(
        request,
        "posts.html",
        {
            "title": "Посты",
            "posts": filter_posts,
            "tags": tag_counts,
            "all_tags": all_tags,
            "search_query": q,
        },
    )

# 3. Страница конкретного поста
@router.get("/posts/{post_id}", name="post_page")
def post_page(request: Request, post_id: int, db: Annotated[Session, Depends(get_db)]):
    post = db.scalars(
        select(models.Post)
        .options(selectinload(models.Post.tags), selectinload(models.Post.author))
        .where(models.Post.id == post_id)
    ).first()

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not Found"
        )

    all_tags = db.scalars(select(models.Tag)).all()
    return templates.TemplateResponse(
        request,
        "post_page.html",
        {
            "title": post.title[:50],
            "post": post,
            "all_tags": all_tags,
        },
    )

@router.get("/about")
def about_index(request: Request):
    return templates.TemplateResponse(request, "about.html", {"title": "About"})
