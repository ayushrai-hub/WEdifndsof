from .celery_app import celery_app


@celery_app.task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_jitter=True, max_retries=5)
def daily_reminder(self):
    # Placeholder: will be implemented after core flows.
    return {"sent": 0}


@celery_app.task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_jitter=True, max_retries=5)
def monthly_report(self):
    # Placeholder: will be implemented after core flows.
    return {"generated": True}

