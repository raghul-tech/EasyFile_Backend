from rest_framework import serializers

from apps.access.models import User
from apps.common.helpers import validate_integer_length
from apps.common.serializers import AppSerializer


class SignupOTPSendSerializer(AppSerializer):

    full_name = serializers.CharField()
    email = serializers.EmailField()
    password = serializers.CharField()
    confirm_password = serializers.CharField()

    def validate(self, attrs):
        """
        Validate that the email doesn't already exist and passwords match.
        """

        email = attrs["email"].strip().lower()
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError("Email already exists")
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError("Passwords do not match")
        attrs["email"] = email
        return attrs


class SignupOTPVerifySerializer(SignupOTPSendSerializer):

    otp = serializers.CharField(validators=[validate_integer_length(4)])
