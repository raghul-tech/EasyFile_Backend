from celery import current_app


def is_celery_available():
    """
    Check whether at least one Celery worker is responding.
    """

    try:
        inspector = current_app.control.inspect(
            timeout=1.0,
        )

        workers = inspector.ping()

        return bool(workers)

    except Exception:
        return False
