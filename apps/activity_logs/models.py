from django.conf import settings
from django.db import models

from apps.activity_logs.config import ActivityStatus
from apps.common.models import (
    COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    COMMON_CHAR_FIELD_MAX_LENGTH,
    AbstractBaseCMModel,
)

# Create your models here.


class FileToolActivityLog(AbstractBaseCMModel):
    """
    Model to track user activity and tool usage.

    Fields:
    - user: ForeignKey to User model
    - anonymous_id: CharField for anonymous user tracking
    - ip_address: GenericIPAddressField for IP address tracking
    - location: CharField for location tracking
    - location_metadata: JSONField for location metadata
    - tool_slug: CharField for tool slug tracking
    - status_code: PositiveSmallIntegerField for status code tracking
    - status: CharField for status tracking
    - file_name: CharField for file name tracking
    - file_size: PositiveIntegerField for file size tracking
    - file_format: CharField for file format tracking
    - error_message: TextField for error message tracking
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )
    anonymous_id = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )
    ip_address = models.GenericIPAddressField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    location = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )
    tool_slug = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )
    status_code = models.PositiveSmallIntegerField()
    status = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH, choices=ActivityStatus.choices
    )
    file_name = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )
    file_size = models.PositiveIntegerField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    file_format = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )
    location_metadata = models.JSONField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    error_message = models.TextField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)

    class Meta(AbstractBaseCMModel.Meta):
        default_related_name = "related_file_tools_activity_logs"
        indexes = [
            models.Index(fields=["anonymous_id", "tool_slug", "created"]),
            models.Index(fields=["ip_address", "tool_slug", "created"]),
            models.Index(fields=["user", "tool_slug", "created"]),
        ]

    def __str__(self):
        """
        Return a human-readable string representation of the activity log.
        Shows either the user's email or the anonymous ID.
        """

        who = self.user.email if self.user else (self.anonymous_id or "anonymous")
        return f"{who} — {self.tool_slug} — {self.status} - {self.ip_address} - {self.file_format}"
