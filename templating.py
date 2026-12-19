from fastapi.templating import Jinja2Templates
from utils import render_markdown, tag_color

def tmpl_engine():
    templates = Jinja2Templates(directory="templates")
    templates.env.filters["md"] = render_markdown
    templates.env.filters["tag_color"] = tag_color
    return templates
