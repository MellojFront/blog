from fastapi import FastAPI

from routers.web import web, posts, favicon

from fastapi.staticfiles import StaticFiles


from database import Base, engine


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API личный блог",
    version="1.0.0",
    description="API для управления постами, тегами и пользователями",
)

app.include_router(favicon.router)
app.include_router(web.router)
app.include_router(posts.router)


app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/media", StaticFiles(directory="media"), name="media")
