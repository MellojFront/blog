import pathlib

from fastapi import APIRouter
from fastapi.responses import FileResponse


router = APIRouter(include_in_schema=False)

FAVICON_SVG = pathlib.Path("/home/melloj/projects/blog/static/icons/favicon.svg")

@router.get("/favicon.ico")
@router.get("/favicon.svg", include_in_schema=False)
async def favicon():
    return FileResponse(FAVICON_SVG, media_type="image/svg+xml")
