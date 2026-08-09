from django.urls import path

from apps.access.views import (
    BaseInfoAPIView,
    LoginAPIView,
    SignUpOTPSendAPIView,
    SignUpOTPVerifyAPIView,
)

APP_URL_PREFIX = "access"


urlpatterns = [
    path(f"{APP_URL_PREFIX}/signup/otp/send", SignUpOTPSendAPIView.as_view()),
    path(f"{APP_URL_PREFIX}/signup/otp/verify", SignUpOTPVerifyAPIView.as_view()),
    path(f"{APP_URL_PREFIX}/login", LoginAPIView.as_view()),
    path(f"{APP_URL_PREFIX}/base-info", BaseInfoAPIView.as_view()),
]
