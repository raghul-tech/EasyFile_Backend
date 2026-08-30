import django_filters as filters
from django.db.models import Count, Q

from apps.access.config import UserAuthProvider, UserRole
from apps.access.models import User
from apps.access.permissions import IsAdminRole
from apps.access.serializers import UserBaseInfoSerializer
from apps.common.views import AppModelListAPIViewSet, AppModelRetrieveAPIViewSet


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

    def get_table_columns(self):
        """
        Return table columns for the admin user list
        """

        return {
            "email": "Email",
            "full_name": "Full Name",
            "username": "Username",
            "phone_number": "Phone Number",
            "user_role.identity": "User Role",
            "auth_provider.identity": "Auth Provider",
            "last_login": "Last Login",
            "is_deleted": "Is Deleted",
            "created": "Created",
        }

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

    def get_meta_for_table(self):
        """
        Return meta data for the admin user list
        """

        meta = super().get_meta_for_table()
        meta["stats"] = (
            super()
            .get_queryset()
            .aggregate(
                total=Count("id"),
                admin=Count("id", filter=Q(user_role=UserRole.admin)),
                user=Count("id", filter=Q(user_role=UserRole.user)),
                google=Count("id", filter=Q(auth_provider=UserAuthProvider.google)),
                email=Count("id", filter=Q(auth_provider=UserAuthProvider.email)),
            )
        )
        return meta


class AdminUserDetailAPIViewSet(AppModelRetrieveAPIViewSet):
    """
    View set for admin user detail
    """

    queryset = User.objects.all()
    serializer_class = UserBaseInfoSerializer
    permission_classes = [IsAdminRole]
