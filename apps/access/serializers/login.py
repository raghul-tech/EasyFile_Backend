from rest_framework import serializers
from rest_framework.authtoken.models import Token

from apps.access.models import User
from apps.common.serializers import AppReadOnlyModelSerializer


class BaseLoginSerializer(AppReadOnlyModelSerializer):
    """Base serializer for login response"""

    token = serializers.SerializerMethodField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = User
        fields = ["id", "uuid", "token", "email", "full_name", "username"]

    def get_token(self, obj):
        """Get or create token for the user"""

        token, _ = Token.objects.get_or_create(user=obj)
        return token.key if token else None
