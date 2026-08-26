import os
import time

from celery import shared_task

from apps.filetools.config import COMPRESS_PDF_DIR, EXCEL_TO_PDF_DIR

CLEANUP_AFTER = 20 * 60  # 20 minutes


def cleanup_directory(directory):
    """
    Delete files older than CLEANUP_AFTER seconds
    from the given directory.
    """

    if not os.path.exists(directory):
        return {
            "deleted": 0,
            "failed": 0,
        }

    current_time = time.time()
    deleted_count = 0
    failed_count = 0

    for filename in os.listdir(directory):
        file_path = os.path.join(directory, filename)

        # Ignore directories.
        if not os.path.isfile(file_path):
            continue

        try:
            file_age = current_time - os.path.getmtime(file_path)

            if file_age > CLEANUP_AFTER:
                os.unlink(file_path)
                deleted_count += 1

        except (FileNotFoundError, PermissionError):
            # File may have already been deleted or is currently in use.
            failed_count += 1

    return {
        "deleted": deleted_count,
        "failed": failed_count,
    }


@shared_task
def cleanup_excel_uploads():
    """Delete Excel conversion files older than 20 minutes."""

    return cleanup_directory(EXCEL_TO_PDF_DIR)


@shared_task
def cleanup_compress_pdfs():
    """Delete PDF compression files older than 20 minutes."""

    return cleanup_directory(COMPRESS_PDF_DIR)
