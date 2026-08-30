import django_filters as filters

from apps.access.models import User
from apps.access.permissions import IsAdminRole
from apps.access.serializers import UserBaseInfoSerializer
from apps.common.views import AppModelListAPIViewSet


class AdminUserListAPIViewSet(AppModelListAPIViewSet):
    """
    View set for admin user list
    """

    class _FilterSet(filters.FilterSet):
        """
        Filter set for admin user list
        """

        class Meta:
            model = User
            fields = [
                "user_role",
                "auth_provider",
                "last_login",
                "is_deleted",
                "deleted_at",
                "created",
            ]

    queryset = User.objects.all()
    serializer_class = UserBaseInfoSerializer
    permission_classes = [IsAdminRole]
    filterset_class = _FilterSet
    search_fields = ["email", "full_name", "username"]

    def get_sorting_options(self):
        """
        Return sorting options for the admin user list
        """

        return {
            "-created": "Created (Newest First)",
            "created": "Created (Oldest First)",
            "-last_login": "Last Login (Newest First)",
            "last_login": "Last Login (Oldest First)",
            "-deleted_at": "Deleted (Newest First)",
            "deleted_at": "Deleted (Oldest First)",
        }
