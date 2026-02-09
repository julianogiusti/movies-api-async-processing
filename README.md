# movies-api-async-processing

![Python](https://img.shields.io/badge/Python-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Celery](https://img.shields.io/badge/Celery-green?logo=celery&logoColor=white)
![RabbitMQ](https://img.shields.io/badge/RabbitMQ-FF6600?logo=rabbitmq&logoColor=white)

Simple Movies API built with FastAPI and Celery to demonstrate asynchronous processing, retries, idempotency and background workers.

This project was created for study purposes, focusing on backend fundamentals rather than feature completeness.

## Tech Stack

- Python 3.14
- FastAPI
- Celery
- RabbitMQ
- SQLite
- SQLAlchemy

## Environment

Ubuntu 24.04.3 LTS

### Requirements

- Python 3.14
- RabbitMQ running locally
- [uv](https://docs.astral.sh/uv/getting-started/installation/) for Python environment management

## Setup

### 1. Create virtual environment

```bash
uv python install 3.14
uv venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
uv pip install -r requirements.txt
```

---

## Running the application

### API (FastAPI)

```bash
uvicorn app.main:app --reload
```

The API will be available at:

- http://localhost:8000
- Swagger UI: http://localhost:8000/docs

Health check:

```bash
curl http://localhost:8000/health
```

## Database

- SQLite is used for simplicity
- The database file (`movies.db`) is created automatically on first run
- No manual migrations are required

## Background processing (Celery)

### 1. Start RabbitMQ

Install and make sure RabbitMQ is running locally:

```bash
sudo apt install rabbitmq-server
sudo service rabbitmq-server start
sudo service rabbitmq-server status
```

### 2. Start Celery worker

```bash
celery -A app.workers.celery_app.celery_app worker --loglevel=info
```

## Processing flow

1. A movie is created via `POST /movies`
2. The movie is saved with status `PENDING`
3. A Celery task is dispatched asynchronously
4. The worker processes the movie:
   - `PENDING → PROCESSING → DONE`
5. In case of transient errors:
   - Automatic retries with exponential backoff
6. After max retries:
   - The movie status is set to `FAILED`

## Idempotency

The background task is idempotent:

- Only movies with status `PENDING` are processed
- Re-delivered or duplicated messages are safely ignored
- This prevents double-processing and inconsistent state

## Retry strategy

- Automatic retries handled by Celery
- Exponential backoff enabled
- Retry jitter disabled (deterministic behavior for study)
- Maximum retries: 3

This setup simulates real-world asynchronous processing while keeping behavior predictable and easy to observe.

## API Endpoints

### Create movie

```json
curl -X POST http://localhost:8000/movies \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Matrix"
  }'
```

### List movies

```bash
curl http://localhost:8000/movies
```

### Get movie by ID

```bash
curl http://localhost:8000/movies/1
```

---

## Project goals

This project intentionally focuses on:

- Asynchronous task processing
- Message-driven architecture concepts
- Retry and failure handling
- Idempotent background jobs
- Clean and readable code structure

## Notes

- Designed to run locally
- Optimized for clarity rather than scale
- Suitable as a learning project and technical discussion reference
