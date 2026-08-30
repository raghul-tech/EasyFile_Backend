# flake8: noqa
from .base import *

DEBUG = env.bool("DJANGO_DEBUG", default=False)


# STORAGE
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/5.2/ref/settings/#storages
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

# STATIC
# ------------------------------------------------------------------------------
STATIC_ROOT = str(
    BASE_DIR / "static"
)  # https://docs.djangoproject.com/en/5.2/ref/settings/#static-root
STATIC_URL = (
    "/static/"  # https://docs.djangoproject.com/en/5.2/ref/settings/#static-url
)
STATICFILES_DIRS = [
    str(APPS_DIR / "static"),
]  # https://docs.djangoproject.com/en/5.2/ref/contrib/staticfiles/#std:setting-STATICFILES_DIRS
# https://docs.djangoproject.com/en/5.2/ref/contrib/staticfiles/#staticfiles-finders
STATICFILES_FINDERS = [
    "django.contrib.staticfiles.finders.FileSystemFinder",
    "django.contrib.staticfiles.finders.AppDirectoriesFinder",
]

# MEDIA
# ------------------------------------------------------------------------------
MEDIA_URL = "/media/"
MEDIA_ROOT = str(APPS_DIR / "media")
