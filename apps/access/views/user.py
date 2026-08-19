from apps.access.models import User
from apps.access.serializers import UserUpdateSerializer
from apps.common.views import AppModelUpdateAPIViewSet


class UserUpdateAPIViewSet(AppModelUpdateAPIViewSet):
    """
    API view for updating user information
    """

    serializer_class = UserUpdateSerializer
    queryset = User.objects.all()
