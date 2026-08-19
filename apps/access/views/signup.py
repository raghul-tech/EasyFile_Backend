from django.utils import timezone

from apps.access.models import User
from apps.access.serializers import (
    BaseLoginSerializer,
    SignupOTPSendSerializer,
    SignupOTPVerifySerializer,
)
from apps.common.helpers import generate_otp, validate_otp
from apps.common.mixins import NonAuthAPIViewMixin
from apps.common.otp_throttle import check_and_apply_otp_throttle
from apps.common.outbound import send_otp_for_email_verification
from apps.common.views import AppAPIView


class SignUpOTPSendAPIView(NonAuthAPIViewMixin, AppAPIView):

    serializer_class = SignupOTPSendSerializer

    def post(self, request, *args, **kwargs):
        """
        Send OTP to the user's email for signup
        """

        serializer = self.get_valid_serializer()
        email = serializer.data.get("email")
        full_name = serializer.data.get("full_name")
        try:
            check_and_apply_otp_throttle(email, "signup")
        except Exception as e:
            return self.send_error_response(
                data=str(e), action_code="OTP_RATE_LIMIT_EXCEEDED"
            )
        try:
            if otp := generate_otp(email):
                send_otp_for_email_verification(full_name, email, otp)
                return self.send_response(
                    data="OTP sent successfully", action_code="OTP_GENERATION_SUCCESS"
                )
        except Exception as e:
            return self.send_error_response(
                data=str(e), action_code="OTP_GENERATION_FAILED"
            )


class SignUpOTPVerifyAPIView(NonAuthAPIViewMixin, AppAPIView):

    serializer_class = SignupOTPVerifySerializer

    def post(self, request, *args, **kwargs):
        """
        Verify OTP for signup
        """

        serializer = self.get_valid_serializer()
        if validate_otp(serializer.data.get("email"), serializer.data.get("otp")):
            try:
                user = User.objects.create_user(
                    email=serializer.data.get("email"),
                    password=serializer.data.get("password"),
                    full_name=serializer.data.get("full_name"),
                    email_verified=True,
                    email_verified_at=timezone.now(),
                )
            except Exception as e:
                return self.send_error_response(
                    data=str(e), action_code="USER_CREATION_FAILED"
                )
            user.update_last_login()
            return self.send_response(
                data=BaseLoginSerializer(user).data,
                action_code="OTP_VERIFICATION_SUCCESS",
            )
        return self.send_error_response(
            data="Invalid OTP", action_code="OTP_VERIFICATION_FAILED"
        )
