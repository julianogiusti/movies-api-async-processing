import time

from app.db.session import SessionLocal
from app.db.models import Movie, MovieStatus
from app.workers.celery_app import celery_app


@celery_app.task(
    bind=True,
    retry_backoff=True, # Exponential backoff (2s, 4s, 8s...)
    retry_jitter=False, # Deterministic retries (for study)
    retry_kwargs={"max_retries": 3},
)
def process_movie(self, movie_id: int):
    db = SessionLocal()
    movie = None

    try:
        movie = db.get(Movie, movie_id)
        if not movie:
            return

        # Idempotency: only process pending movies
        if movie.status != MovieStatus.PENDING:
            return

        movie.status = MovieStatus.PROCESSING
        db.commit()

        # Simulate heavy processing
        time.sleep(5)

        movie.status = MovieStatus.DONE
        db.commit()

    except Exception as exc:
        # Final failure after max retries
        if self.request.retries >= self.max_retries:
            if movie:
                movie.status = MovieStatus.FAILED
                db.commit()
            return

        # Retry transient errors
        raise self.retry(exc=exc)

    finally:
        db.close()
