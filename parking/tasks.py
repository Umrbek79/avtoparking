from celery import shared_task


@shared_task
def debug_task():
    """Infra smoke test — confirms Celery app + task discovery are wired up."""
    return 'pong'
