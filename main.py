from collections import Counter
import re
from typing import Annotated
from uuid import UUID, uuid4

import bleach
from fastapi import Depends, FastAPI, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import markdown
from markupsafe import Markup
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

import models
from utils import get_current_user_mock
from database import Base, engine, get_db
from schemas import PostCreate, PostResponse, UserCreate, UserResponse

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/media", StaticFiles(directory="media"), name="media")
templates = Jinja2Templates(directory="templates")

ALLOWED_TAGS = [
    "p",
    "br",
    "strong",
    "b",
    "em",
    "i",
    "u",
    "s",
    "del",
    "ins",
    "kbd",
    "mark",
    "sub",
    "sup",
    "blockquote",
    "code",
    "pre",
    "h1",
    "h2",
    "h3",
    "h4",
    "ul",
    "ol",
    "li",
    "a",
    "div",
    "span",
]

ALLOWED_ATTRS = {
    "a": ["href", "title", "target"],
    "div": ["align"],
    "p": ["align"],
}

TAG_COLORS = [
    ("#16a34a", "#ffffff"),
    ("#2563eb", "#ffffff"),
    ("#9333ea", "#ffffff"),
    ("#d97706", "#ffffff"),
    ("#db2777", "#ffffff"),
    ("#0d9488", "#ffffff"),
]


def render_markdown(text: str) -> Markup:
    if not text:
        return Markup("")
    text = re.sub(r"~~(.*?)~~", r"<s>\1</s>", text)
    text = re.sub(r"==(.*?)==", r"<mark>\1</mark>", text)
    raw_html = markdown.markdown(
        text, extensions=["fenced_code", "nl2br", "sane_lists"]
    )
    clean_html = bleach.clean(
        raw_html, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRS, strip=True
    )
    return Markup(clean_html)


def tag_color(tag_name: str) -> str:
    idx = sum(ord(ch) for ch in tag_name.lower()) % len(TAG_COLORS)
    bg, _ = TAG_COLORS[idx]
    return bg


templates.env.filters["md"] = render_markdown
templates.env.filters["tag_color"] = tag_color


# получение или создание тегов бд
def get_or_create_tags(db: Session, tags_str: str) -> list[models.Tag]:
    tag_names = list({t.strip() for t in tags_str.split(",") if t.strip()})
    if not tag_names:
        return []

    existing_tags = db.scalars(
        select(models.Tag).where(models.Tag.name.in_(tag_names))
    ).all()
    existing_map = {tag.name: tag for tag in existing_tags}

    result_tags = []
    for name in tag_names:
        if name in existing_map:
            result_tags.append(existing_map[name])
        else:
            new_tag = models.Tag(name=name)
            db.add(new_tag)
            result_tags.append(new_tag)
    return result_tags



# 1. Главная страница (последние 2 поста)
@app.get("/", include_in_schema=False, name="home")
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
@app.get("/posts", include_in_schema=False)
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
@app.get("/posts/{post_id}", include_in_schema=False, name="post_page")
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


# Создание поста
@app.post("/posts", include_in_schema=True)
def create_post(
    db: Annotated[Session, Depends(get_db)],
    title: Annotated[str, Form()],
    content: Annotated[str, Form(...)],
    tags: Annotated[str, Form()],
    user_id: Annotated[UUID, Depends(get_current_user_mock)],
):
    tags_objs = get_or_create_tags(db, tags)

    new_post = models.Post(
        title=title,
        content=content,
        user_id=user_id,
        tags=tags_objs,
    )
    db.add(new_post)
    db.commit()
    return RedirectResponse(url="/posts", status_code=303)


# 5. Редактирование поста
@app.post("/posts/{post_id}/edit", include_in_schema=False)
def edit_post(
    post_id: int,
    db: Annotated[Session, Depends(get_db)],
    title: str = Form(...),
    content: str = Form(...),
    tags: str = Form(""),
):
    post = db.scalars(
        select(models.Post)
        .options(selectinload(models.Post.tags))
        .where(models.Post.id == post_id)
    ).first()

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not Found"
        )

    post.title = title
    post.content = content
    post.tags = get_or_create_tags(db, tags)

    db.commit()
    return RedirectResponse(url=f"/posts/{post_id}", status_code=303)


# 6. Удаление поста
@app.post("/posts/{post_id}/delete", include_in_schema=False)
def delete_post(post_id: int, db: Annotated[Session, Depends(get_db)]):
    post = db.scalars(select(models.Post).where(models.Post.id == post_id)).first()
    if post:
        db.delete(post)
        db.commit()
    return RedirectResponse(url="/posts", status_code=303)


@app.post("/api/preview", include_in_schema=False)
def preview_markdown(content: str = Form("")):
    return HTMLResponse(content=str(render_markdown(content)))


@app.get("/about", include_in_schema=False)
def about_index(request: Request):
    return templates.TemplateResponse(request, "about.html", {"title": "About"})
