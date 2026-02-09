from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.models import Movie
from app.db.session import SessionLocal
from app.movies.schemas import MovieCreate, MovieRead
from app.workers.tasks import process_movie

router = APIRouter(prefix="/movies", tags=["movies"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("", response_model=MovieRead)
def create_movie(payload: MovieCreate, db: Session = Depends(get_db)):
    movie = Movie(title=payload.title)
    db.add(movie)
    db.commit()
    db.refresh(movie)

    process_movie.delay(movie.id)

    return movie


@router.get("", response_model=list[MovieRead])
def list_movies(db: Session = Depends(get_db)):
    return db.query(Movie).all()


@router.get("/{movie_id}", response_model=MovieRead)
def get_movie(movie_id: int, db=Depends(get_db)):
    movie = db.get(Movie, movie_id)

    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    return {
        "id": movie.id,
        "title": movie.title,
        "status": movie.status,
    }
