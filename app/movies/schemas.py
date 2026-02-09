from pydantic import BaseModel
from app.db.models import MovieStatus


class MovieCreate(BaseModel):
    title: str


class MovieRead(BaseModel):
    id: int
    title: str
    status: MovieStatus

    class Config:
        from_attributes = True
