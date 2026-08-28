import os
import time

from celery import shared_task
from django.conf import settings

CLEANUP_AFTER = 60 * 60  # 60 minutes

MEDIA_TMP_ROOT = os.path.join(settings.MEDIA_ROOT, "tmp")


def cleanup_media_tmp(root_dir=MEDIA_TMP_ROOT):
    """
    Recursively walk root_dir, deleting any FILE older than CLEANUP_AFTER
    seconds. After files are handled, remove any directory (at any depth)
    that ends up empty — including nested subfolders.
    """

    if not os.path.exists(root_dir):
        return {"deleted_files": 0, "deleted_dirs": 0, "failed": 0}

    current_time = time.time()
    deleted_files = 0
    deleted_dirs = 0
    failed = 0

    # topdown=False walks children before their parent directory — required
    # so that by the time we check whether a folder is empty, any files
    # inside it (and any now-empty subfolders) have already been handled
    for dirpath, dirnames, filenames in os.walk(root_dir, topdown=False):

        for filename in filenames:
            file_path = os.path.join(dirpath, filename)
            try:
                file_age = current_time - os.path.getmtime(file_path)
                if file_age > CLEANUP_AFTER:
                    os.unlink(file_path)
                    deleted_files += 1
            except (FileNotFoundError, PermissionError):
                failed += 1

        # after handling files at this level, remove this directory if
        # it's now empty — but never remove root_dir itself
        if dirpath != root_dir:
            try:
                if not os.listdir(dirpath):
                    os.rmdir(dirpath)
                    deleted_dirs += 1
            except (FileNotFoundError, PermissionError, OSError):
                failed += 1

    return {
        "deleted_files": deleted_files,
        "deleted_dirs": deleted_dirs,
        "failed": failed,
    }


@shared_task
def cleanup_media_tmp_task():
    """
    Single periodic task that sweeps the entire media/tmp tree:
    deletes any file older than 60 minutes, and removes any
    directory (at any nesting depth) left empty afterward.
    """

    return cleanup_media_tmp()
