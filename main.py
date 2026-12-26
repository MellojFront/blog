from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from slowapi.middleware import SlowAPIASGIMiddleware
from slowapi.errors import RateLimitExceeded


from routers.web import web, posts
from routers.public import auth, get_all_tags, get_post, get_user
from database import Base, engine
from config import settings
from limiter import limiter
from utils import rate_limit_handler

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Внутренняя документация API-блог",
    version="1.0.0",
    docs_url="/docs" if settings.dev else None,
    redoc_url="/redoc" if settings.dev else None,
    openapi_url="/openapi.json" if settings.dev else None,
)

public_app = FastAPI(
    title="Открытая документация Blog/basta",
    version="1.0.0",
    docs_url="/docs" if settings.dev else None,
    redoc_url="/redoc" if settings.dev else None,
    openapi_url="/openapi.json" if settings.dev else None,
)

public_app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Internal API-router
app.include_router(web.router)
app.include_router(posts.router)

# EXternal API-router
public_app.state.limiter = limiter
public_app.add_exception_handler(RateLimitExceeded, rate_limit_handler)
public_app.add_middleware(SlowAPIASGIMiddleware)
public_app.include_router(auth.auth_bp)
public_app.include_router(get_post.router)
public_app.include_router(get_all_tags.router)
public_app.include_router(get_user.router)


# Connect External API to app
app.mount(settings.public_api_prefix, public_app)


app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/media", StaticFiles(directory="media"), name="media")
