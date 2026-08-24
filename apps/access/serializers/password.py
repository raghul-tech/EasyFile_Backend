from rest_framework import serializers

from apps.access.models import User
from apps.common.helpers import validate_integer_length
from apps.common.serializers import AppSerializer


class ForgetPasswordSendOTPSerializer(AppSerializer):
    """
    Serializer for sending OTP to user's email for password reset
    """

    email = serializers.EmailField()

    def validate(self, attrs):
        """
        Validate that the email exists in the database.
        """

        email = attrs["email"].strip().lower()
        user = User.objects.filter(email=email).first()
        if not user:
            raise serializers.ValidationError("Email does not exist")
        attrs["email"] = email
        attrs["user"] = user
        return attrs


class ForgetPasswordVerifyOTPSerializer(ForgetPasswordSendOTPSerializer):
    """
    Serializer for verifying OTP for password reset
    """

    otp = serializers.CharField(validators=[validate_integer_length(4)])


class ForgetPasswordResetSerializer(ForgetPasswordSendOTPSerializer):
    """
    Serializer for resetting password after OTP verification
    """

    reset_token = serializers.CharField()
    new_password = serializers.CharField()
    confirm_password = serializers.CharField()

    def validate(self, attrs):
        """
        Validate that the new password and confirm password match.
        """

        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError("Passwords do not match")
        return super().validate(attrs)
