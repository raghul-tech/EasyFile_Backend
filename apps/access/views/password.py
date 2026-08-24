from apps.access.serializers import (
    ForgetPasswordResetSerializer,
    ForgetPasswordSendOTPSerializer,
    ForgetPasswordVerifyOTPSerializer,
)
from apps.common.helpers import (
    generate_otp,
    generate_reset_token,
    validate_otp,
    validate_reset_token,
)
from apps.common.mixins import NonAuthAPIViewMixin
from apps.common.otp_throttle import check_and_apply_otp_throttle
from apps.common.outbound import send_forget_password_otp
from apps.common.views import AppAPIView


class ForgetPasswordSendOTPAPIView(NonAuthAPIViewMixin, AppAPIView):
    """
    View for sending OTP for password reset
    """

    serializer_class = ForgetPasswordSendOTPSerializer

    def post(self, request, *args, **kwargs):
        """
        Send OTP for password reset
        """

        serializer = self.get_valid_serializer()
        user = serializer.validated_data["user"]
        try:
            check_and_apply_otp_throttle(user.uuid, "forget_password")
        except Exception as e:
            return self.send_error_response(
                str(e), action_code="OTP_RATE_LIMIT_EXCEEDED"
            )
        if otp := generate_otp(user.uuid):
            send_forget_password_otp(user.full_name, user.email, otp)
            return self.send_response(
                "If an account exists with this email, an OTP has been sent."
            )
        return self.send_error_response(
            "Failed to generate OTP", action_code="OTP_GENERATION_FAILED"
        )


class ForgetPasswordVerifyOTPAPIView(NonAuthAPIViewMixin, AppAPIView):
    """
    View for verifying OTP for password reset
    """

    serializer_class = ForgetPasswordVerifyOTPSerializer

    def post(self, request, *args, **kwargs):
        """
        Verify OTP for password reset
        """

        serializer = self.get_valid_serializer()
        user = serializer.validated_data["user"]
        otp = serializer.validated_data["otp"]
        if validate_otp(user.uuid, otp):
            if token := generate_reset_token(user):
                return self.send_response(
                    data={"message": "OTP verified successfully", "reset_token": token}
                )
        return self.send_error_response("Invalid OTP", action_code="INVALID_OTP")


class ForgetPasswordResetAPIView(NonAuthAPIViewMixin, AppAPIView):
    """
    View for resetting password after OTP verification
    """

    serializer_class = ForgetPasswordResetSerializer

    def post(self, request, *args, **kwargs):
        """
        Reset password using reset token
        """

        serializer = self.get_valid_serializer()
        reset_token = serializer.validated_data["reset_token"]
        new_password = serializer.validated_data["new_password"]
        user = serializer.validated_data["user"]
        if validate_reset_token(user, reset_token):
            user.set_password(new_password)
            user.save()
            return self.send_response(data={"message": "Password reset successfully"})
        return self.send_error_response(
            "Invalid reset token", action_code="INVALID_RESET_TOKEN"
        )
