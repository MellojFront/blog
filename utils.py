import re
import markdown
import bleach

from fastapi import Request
from starlette.responses import Response
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded


from markupsafe import Markup
from config import ALLOWED_ATTRS, ALLOWED_TAGS, TAG_COLORS
from database import get_db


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


def rate_limit_handler(request: Request, exc: Exception) -> Response:
    """Возвращает ответ 429 при срабатывании лимита slowapi."""
    if isinstance(exc, RateLimitExceeded):
        return _rate_limit_exceeded_handler(request, exc)
    raise exc