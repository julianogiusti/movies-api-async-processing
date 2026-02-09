from fastapi import FastAPI

from app.db.base import Base
from app.db.session import engine
from app.movies.router import router as movies_router

app = FastAPI(title="Movies API")


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health():
    return {"status": "ok"}


app.include_router(movies_router)
