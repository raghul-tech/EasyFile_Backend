from django.urls import path

from apps.access.views import (
    AdminUserDetailAPIViewSet,
    AdminUserListAPIViewSet,
    BaseInfoAPIView,
    ForgetPasswordResetAPIView,
    ForgetPasswordSendOTPAPIView,
    ForgetPasswordVerifyOTPAPIView,
    GoogleCallbackAPIView,
    GoogleExchangeAPIView,
    GoogleLoginURLAPIView,
    LoginAPIView,
    LogoutAPIView,
    SignUpOTPSendAPIView,
    SignUpOTPVerifyAPIView,
    UserDestroyAPIView,
    UserUpdateAPIViewSet,
)
from apps.common.router import AppSimpleRouter

APP_URL_PREFIX = "access"
ADMIN_APP_URL_PREFIX = "admin/access"
router = AppSimpleRouter()

router.register(
    f"{APP_URL_PREFIX}/user/update", UserUpdateAPIViewSet, basename="user-update"
)
router.register(
    f"{ADMIN_APP_URL_PREFIX}/user/list",
    AdminUserListAPIViewSet,
    basename="admin-user-list",
)
router.register(
    f"{ADMIN_APP_URL_PREFIX}/user/detail",
    AdminUserDetailAPIViewSet,
    basename="admin-user-detail",
)

urlpatterns = [
    path(f"{APP_URL_PREFIX}/signup/otp/send", SignUpOTPSendAPIView.as_view()),
    path(f"{APP_URL_PREFIX}/signup/otp/verify", SignUpOTPVerifyAPIView.as_view()),
    path(f"{APP_URL_PREFIX}/login", LoginAPIView.as_view()),
    path(f"{APP_URL_PREFIX}/logout", LogoutAPIView.as_view()),
    path(f"{APP_URL_PREFIX}/google/login", GoogleLoginURLAPIView.as_view()),
    path(f"{APP_URL_PREFIX}/google/callback", GoogleCallbackAPIView.as_view()),
    path(f"{APP_URL_PREFIX}/google/exchange", GoogleExchangeAPIView.as_view()),
    path(f"{APP_URL_PREFIX}/base-info", BaseInfoAPIView.as_view()),
    path(f"{APP_URL_PREFIX}/user/delete", UserDestroyAPIView.as_view()),
    path(
        f"{APP_URL_PREFIX}/forget-password/otp/send",
        ForgetPasswordSendOTPAPIView.as_view(),
    ),
    path(
        f"{APP_URL_PREFIX}/forget-password/otp/verify",
        ForgetPasswordVerifyOTPAPIView.as_view(),
    ),
    path(
        f"{APP_URL_PREFIX}/forget-password/reset", ForgetPasswordResetAPIView.as_view()
    ),
] + router.urls
