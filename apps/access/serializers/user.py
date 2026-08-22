from rest_framework import serializers

from apps.access.models import User
from apps.common.serializers import AppUpdateModelSerializer


class UserUpdateSerializer(AppUpdateModelSerializer):
    """
    Serializer for updating user information
    """

    username = serializers.CharField(required=False)
    full_name = serializers.CharField(required=False)
    phone_number = serializers.CharField(
        required=False, allow_blank=True, allow_null=True
    )
    old_password = serializers.CharField(write_only=True, required=False)
    new_password = serializers.CharField(write_only=True, required=False)

    class Meta(AppUpdateModelSerializer.Meta):
        model = User
        fields = [
            "username",
            "full_name",
            "phone_number",
            "old_password",
            "new_password",
        ]

    def validate(self, attrs):
        """
        Validate the password change request
        """

        old_password = attrs.get("old_password", None)
        new_password = attrs.get("new_password", None)
        phone_number = attrs.get("phone_number", None)
        if phone_number:
            if len(phone_number) != 10 and len(phone_number) != 12:
                raise serializers.ValidationError(
                    {"phone_number": "Phone number must be 10 or 12 digits"}
                )
        if old_password and new_password:
            if old_password == new_password:
                raise serializers.ValidationError(
                    {"new_password": "New password must be different from old password"}
                )
            if not self.get_user().check_password(old_password):
                raise serializers.ValidationError(
                    {"old_password": "Incorrect old password"}
                )
        return attrs

    def update(self, instance, validated_data):
        """
        Update the user instance
        """

        old_password = validated_data.get("old_password", None)
        new_password = validated_data.get("new_password", None)

        if old_password and new_password:
            instance.set_password(new_password)

        return super().update(instance, validated_data)
