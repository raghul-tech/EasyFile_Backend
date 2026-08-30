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
                "last_login",
                "created",
            ]

    queryset = User.objects.all()
    serializer_class = UserBaseInfoSerializer
    permission_classes = [IsAdminRole]
    filterset_class = _FilterSet
