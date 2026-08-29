import uuid

from django.conf import settings
from django.db import models

from apps.common.managers import BaseManager

# Create your models here.
COMMON_CHAR_FIELD_MAX_LENGTH = 512
COMMON_NULLABLE_FIELD_CONFIG = {
    "default": None,
    "null": True,
}
COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG = {
    **COMMON_NULLABLE_FIELD_CONFIG,
    "blank": True,
}


class AbstractBaseModel(models.Model):
    """
    Abstract base model for all models in the application.
    *****Fields*****
    - uuid: UUIDField
    - created: DateTimeField
    - modified: DateTimeField
    """

    uuid = models.UUIDField(default=uuid.uuid4, unique=True)
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    objects = BaseManager()

    class Meta:
        ordering = ["-created"]
        abstract = True

    def __str__(self):
        """String representation of the model."""

        return f"{self.__class__.__name__} - {self.uuid}"


class AbstractBaseCMModel(AbstractBaseModel):
    """
    Abstract base model for all models in the application.
    *****Fields*****
    - created_by: ForeignKey
    - modified_by: ForeignKey
    """

    created_by = models.ForeignKey(
        to=settings.AUTH_USER_MODEL,
        related_name="created_%(class)s",
        on_delete=models.SET_DEFAULT,
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )
    modified_by = models.ForeignKey(
        to=settings.AUTH_USER_MODEL,
        related_name="modified_by_%(class)s",
        on_delete=models.SET_DEFAULT,
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )

    class Meta(AbstractBaseModel.Meta):
        abstract = True
