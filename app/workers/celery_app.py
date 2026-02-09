from celery import Celery

celery_app = Celery(
    "movies",
    broker="amqp://guest:guest@localhost:5672//",
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
)

celery_app.conf.task_routes = {
    "app.workers.tasks.process_movie": {"queue": "movies.default"},
}

celery_app.conf.task_queues = {
    "movies.default": {},
    "movies.dlq": {},
}

import app.workers.tasks
