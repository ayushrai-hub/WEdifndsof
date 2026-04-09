import os

from celery import Celery


def make_celery():
    redis_url = os.environ.get("REDIS_URL", "redis://redis:6379/0")
    app = Celery(
        "ppa",
        broker=redis_url,
        backend=redis_url,
        include=["worker.tasks"],
    )
    app.conf.update(
        task_track_started=True,
        task_time_limit=60 * 10,
        task_soft_time_limit=60 * 9,
    )
    return app


celery_app = make_celery()

