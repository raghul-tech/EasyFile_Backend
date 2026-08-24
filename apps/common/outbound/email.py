from django.conf import settings
from django.template.loader import render_to_string

from apps.common.tasks import trigger_email


def send_otp_for_email_verification(full_name, email, otp):
    """
    Send OTP for email verification
    """

    user_context = {
        "full_name": full_name,
        "otp": otp,
        "brand_logo_url": settings.BRAND_LOGO_URL,
    }
    html_message = render_to_string("send_email_otp_verify.html", user_context)
    trigger_email.delay(
        subject="Your EasyFile verification code",
        html_message=html_message,
        recipients=email,
    )


def send_forget_password_otp(full_name, email, otp):
    """
    Send OTP for forget password
    """

    user_context = {
        "full_name": full_name,
        "otp": otp,
        "brand_logo_url": settings.BRAND_LOGO_URL,
    }
    html_message = render_to_string("forget_password_otp_verify.html", user_context)
    trigger_email.delay(
        subject="Your EasyFile password reset code",
        html_message=html_message,
        recipients=email,
    )
