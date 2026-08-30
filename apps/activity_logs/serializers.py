from rest_framework import serializers

from apps.access.models import User
from apps.access.serializers import UserBaseInfoSerializer
from apps.activity_logs.config import ActivityStatus
from apps.activity_logs.models import FileToolActivityLog
from apps.common.serializers import AppReadOnlyModelSerializer


class FileToolActivityLogListSerializer(AppReadOnlyModelSerializer):

    email = serializers.SerializerMethodField()

    def get_email(self, obj):
        """Get user email if user exists, otherwise return None"""

        return obj.user.email if obj.user else None

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = FileToolActivityLog
        fields = [
            "id",
            "uuid",
            "email",
            "anonymous_id",
            "ip_address",
            "location",
            "tool_slug",
            "status",
            "created",
        ]

    def get_filter_meta(self):
        """
        Return filter metadata for ActivityStatus choices
        """

        return {
            "status": self.serialize_dj_choices(ActivityStatus),
            "tool_slug": self.serialize_field_choices(self.Meta.model, "tool_slug"),
            "file_format": self.serialize_field_choices(self.Meta.model, "file_format"),
            "anonymous_id": self.serialize_field_choices(
                self.Meta.model, "anonymous_id"
            ),
            "location": self.serialize_field_choices(self.Meta.model, "location"),
            "ip_address": self.serialize_field_choices(self.Meta.model, "ip_address"),
            "email": self.serialize_field_choices(User, "email"),
        }


class FileToolActivityLogDetailSerializer(FileToolActivityLogListSerializer):

    user = UserBaseInfoSerializer()

    class Meta(FileToolActivityLogListSerializer.Meta):
        fields = FileToolActivityLogListSerializer.Meta.fields + [
            "user",
            "file_name",
            "file_size",
            "file_format",
            "error_message",
            "status_code",
            "location_metadata",
        ]
