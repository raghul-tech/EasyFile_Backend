from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated

from apps.access.config import UserRole


class IsAdminRole(IsAuthenticated):
    """
    Permission to restrict a view to admin-role users only.
    """

    def has_permission(self, request, view):
        """Verify the requesting user is authenticated and has the admin role."""

        if not super().has_permission(request, view):
            return False
        if request.user.user_role == UserRole.admin:
            return True
        raise PermissionDenied("Invalid user")
