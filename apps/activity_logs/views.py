import django_filters as filters

from apps.access.permissions import IsAdminRole
from apps.activity_logs.models import FileToolActivityLog
from apps.activity_logs.serializers import (
    FileToolActivityLogDetailSerializer,
    FileToolActivityLogListSerializer,
)
from apps.common.views import AppModelListAPIViewSet, AppModelRetrieveAPIViewSet


class FileToolActivityLogListAPIViewSet(AppModelListAPIViewSet):
    """
    View set for file tool activity logs
    """

    class _FilterSet(filters.FilterSet):
        """
        Filter set for file tool activity logs
        """

        email = filters.CharFilter(field_name="user__email", lookup_expr="icontains")
        user = filters.CharFilter(field_name="user__uuid", lookup_expr="exact")

        class Meta:
            model = FileToolActivityLog
            fields = [
                "email",
                "user",
                "anonymous_id",
                "ip_address",
                "location",
                "tool_slug",
                "status_code",
                "status",
                "file_name",
                "file_size",
                "file_format",
            ]

    permission_classes = [IsAdminRole]
    filterset_class = _FilterSet
    search_fields = [
        "user__email",
        "user__full_name",
        "location",
        "tool_slug",
        "file_format",
    ]
    ordering = ["-created"]
    queryset = FileToolActivityLog.objects.all()
    serializer_class = FileToolActivityLogListSerializer


class FileToolActivityLogDetailAPIViewSet(AppModelRetrieveAPIViewSet):
    """
    View set for file tool activity log detail
    """

    permission_classes = [IsAdminRole]
    queryset = FileToolActivityLog.objects.all()
    serializer_class = FileToolActivityLogDetailSerializer
