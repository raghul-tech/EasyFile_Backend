import phonenumbers
from rest_framework import serializers

from apps.access.config import UserAuthProvider, UserRole
from apps.access.models import User
from apps.common.helpers import ChoiceDisplayField
from apps.common.serializers import AppReadOnlyModelSerializer, AppUpdateModelSerializer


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
            try:
                parsed_number = phonenumbers.parse(phone_number, None)
                if not phonenumbers.is_valid_number(parsed_number):
                    raise serializers.ValidationError(
                        {"error": "Invalid phone number format"}
                    )
                # Store in E.164 format (international standard)
                attrs["phone_number"] = phonenumbers.format_number(
                    parsed_number, phonenumbers.PhoneNumberFormat.E164
                )
            except phonenumbers.NumberParseException:
                raise serializers.ValidationError(
                    {"error": "Invalid phone number format"}
                )
        if old_password and new_password:
            if old_password == new_password:
                raise serializers.ValidationError(
                    {"error": "New password must be different from old password"}
                )
            if not self.get_user().check_password(old_password):
                raise serializers.ValidationError({"error": "Incorrect old password"})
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


class UserBaseInfoSerializer(AppReadOnlyModelSerializer):

    user_role = ChoiceDisplayField()
    auth_provider = ChoiceDisplayField()

    class Meta(AppReadOnlyModelSerializer.Meta):
        model = User
        fields = [
            "id",
            "uuid",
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
            "created",
        ]

    def get_filter_meta(self):
        return {
            "user_role": self.serialize_dj_choices(UserRole),
            "auth_provider": self.serialize_dj_choices(UserAuthProvider),
        }
