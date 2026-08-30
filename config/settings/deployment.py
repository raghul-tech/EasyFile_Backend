# flake8: noqa: F401
from .base import *

DEBUG = env.bool("DJANGO_DEBUG", default=False)
