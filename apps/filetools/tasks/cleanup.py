import os
import time

from celery import shared_task

from apps.filetools.config import UPLOAD_DIR

CLEANUP_AFTER = 24 * 60 * 60  # 24 hours


@shared_task
def cleanup_excel_uploads():
    """Delete Excel upload files older than 24 hours."""

    if not os.path.exists(UPLOAD_DIR):
        return {
            "deleted": 0,
            "failed": 0,
        }

    current_time = time.time()
    deleted_count = 0
    failed_count = 0

    for filename in os.listdir(UPLOAD_DIR):
        file_path = os.path.join(UPLOAD_DIR, filename)

        if not os.path.isfile(file_path):
            continue

        try:
            file_age = current_time - os.path.getmtime(file_path)

            if file_age > CLEANUP_AFTER:
                os.unlink(file_path)
                deleted_count += 1

        except (FileNotFoundError, PermissionError):
            # File may have been deleted or is currently being used.
            failed_count += 1
            continue

    return {
        "deleted": deleted_count,
        "failed": failed_count,
    }
