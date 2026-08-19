from rest_framework import serializers
from rest_framework.authtoken.models import Token

from apps.access.config import UserRole
from apps.access.models import User
from apps.common.helpers import ChoiceDisplayField
from apps.common.serializers import AppReadOnlyModelSerializer, AppSerializer


class BaseLoginSerializer(AppReadOnlyModelSerializer):
    """Base serializer for login response"""

    token = serializers.SerializerMethodField()
    user_role = ChoiceDisplayField()
    auth_provider = ChoiceDisplayField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = User
        fields = [
            "id",
            "uuid",
            "token",
            "email",
            "full_name",
            "username",
            "user_role",
            "auth_provider",
            "phone_number",
            "email_verified",
            "email_verified_at",
            "last_login",
            "is_active",
            "is_deleted",
        ]

    def get_token(self, obj):
        """Get or create token for the user"""

        token, _ = Token.objects.get_or_create(user=obj)
        return token.key if token else None


class LoginValidateSerializer(AppSerializer):
    """Serializer for login validation"""

    email = serializers.EmailField()
    password = serializers.CharField()
    user_role = serializers.CharField(default=UserRole.user)

    def validate(self, attrs):
        """Validate email and password"""

        email = attrs["email"].strip().lower()
        user = User.objects.filter(email=email).first()
        if not user:
            raise serializers.ValidationError("User not found")
        if not user.check_password(attrs["password"]):
            raise serializers.ValidationError("Invalid password")
        if user.user_role != attrs["user_role"]:
            raise serializers.ValidationError("Invalid user role")
        attrs["user"] = user
        return attrs
