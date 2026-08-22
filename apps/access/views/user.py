from apps.access.models import User
from apps.access.serializers import UserUpdateSerializer
from apps.common.views import AppAPIView, AppModelUpdateAPIViewSet


class UserUpdateAPIViewSet(AppModelUpdateAPIViewSet):
    """
    API view for updating user information
    """

    serializer_class = UserUpdateSerializer
    queryset = User.objects.all()


class UserDestroyAPIView(AppAPIView):
    """
    API view for deleting user
    """

    def delete(self, request, *args, **kwargs):
        """
        Delete the user instance
        """

        user = self.get_user()
        if not user.is_deleted:
            user.is_deleted = True
            user.save()
            if request.auth:
                request.auth.delete()
            return self.send_response(
                {"message": "User deleted successfully"}, action_code="USER_DELETED"
            )
        return self.send_response(
            {"message": "User already deleted"}, action_code="USER_ALREADY_DELETED"
        )
