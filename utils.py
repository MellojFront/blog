import re
import markdown
import bleach
import models

from sqlalchemy.orm import Session
from typing import Annotated
from uuid import UUID
from fastapi import Depends
from markupsafe import Markup
from config import ALLOWED_ATTRS, ALLOWED_TAGS, TAG_COLORS
from database import get_db


# заглушка пользователь
def get_current_user_mock(db: Annotated[Session, Depends(get_db)]) -> UUID:
    # Проверка если есть юзер в БД, возьмет его
    user = db.query(models.User).first()
    if user:
        return user.id

    # Если таблицы users еще нет и на user_id в Post НЕТ внешнего ключа (ForeignKey)
    return UUID("11111111-1111-1111-1111-111111111111")


# рендер md/tag color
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
