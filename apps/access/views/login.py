import requests
from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from django.shortcuts import redirect
from django.utils import timezone
from google.auth import exceptions as google_exceptions
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token

from apps.access.config import UserAuthProvider
from apps.access.models import User
from apps.access.serializers import BaseLoginSerializer, LoginValidateSerializer
from apps.common.mixins import NonAuthAPIViewMixin
from apps.common.views import AppAPIView


class LoginAPIView(NonAuthAPIViewMixin, AppAPIView):

    serializer_class = LoginValidateSerializer

    def post(self, request, *args, **kwargs):
        """API endpoint for user login"""

        serializer = self.get_valid_serializer()
        user = serializer.validated_data.get("user")
        user.update_last_login()
        return self.send_response(BaseLoginSerializer(user).data)


class BaseInfoAPIView(AppAPIView):

    def get(self, request, *args, **kwargs):
        """API endpoint for base info"""

        user = self.get_user()
        return self.send_response(BaseLoginSerializer(user).data)


class GoogleLoginURLAPIView(NonAuthAPIViewMixin, AppAPIView):

    def get(self, request):
        """
        Get Google login URL
        """

        url = (
            f"{settings.GOOGLE_OAUTH_LINK}"
            f"?client_id={settings.GOOGLE_CLIENT_ID}"
            f"&redirect_uri={settings.GOOGLE_REDIRECT_URI}"
            "&response_type=code"
            "&scope=openid%20email%20profile"
        )
        return self.send_response({"url": url})


class GoogleCallbackAPIView(NonAuthAPIViewMixin, AppAPIView):
    """
    Google callback API view
    """

    def get(self, request):
        """GET request for Google callback"""

        code = request.GET.get("code")
        token_res = requests.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code": code,
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "redirect_uri": settings.GOOGLE_REDIRECT_URI,
                "grant_type": "authorization_code",
            },
        )
        tokens = token_res.json()

        try:
            idinfo = google_id_token.verify_oauth2_token(
                tokens["id_token"],
                google_requests.Request(),
                settings.GOOGLE_CLIENT_ID,
                clock_skew_in_seconds=10,
            )  # allow 10 seconds clock skew
        except google_exceptions.GoogleAuthError as e:
            return redirect(
                f"{settings.FRONTEND_URL}/auth/google/callback?error={str(e)}"
            )
        except Exception as e:
            return redirect(
                f"{settings.FRONTEND_URL}/auth/google/callback?error={str(e)}"
            )
        email = idinfo["email"]
        first_name = idinfo.get("given_name", "")
        last_name = idinfo.get("family_name", "")
        google_email_verified = idinfo.get("email_verified", False)
        google_id = idinfo.get("sub", "")
        with transaction.atomic():
            if user := User.objects.filter(email=email).first():
                if not user.email_verified:
                    user.full_name = f"{first_name} {last_name}"
                    user.email_verified_at = timezone.now()
                    user.email_verified = google_email_verified
                    user.google_id = google_id
                    user.auth_provider = UserAuthProvider.google
                    user.save()
            else:
                user = User.objects.create_user(
                    email=email,
                    full_name=f"{first_name} {last_name}",
                    google_id=google_id,
                    email_verified=google_email_verified,
                    email_verified_at=timezone.now(),
                    auth_provider=UserAuthProvider.google,
                )

            cache.set(f"oauth_exchange:{google_id}", user.id, timeout=60)
        return redirect(f"{settings.FRONTEND_REDIRECT_URL}?google_id={google_id}")


class GoogleExchangeAPIView(NonAuthAPIViewMixin, AppAPIView):
    """
    Google exchange API view
    """

    def post(self, request):
        """POST request for Google exchange"""

        google_id = request.data.get("google_id")
        user_id = cache.get(f"oauth_exchange:{google_id}")
        if not user_id:
            return self.send_error_response({"error": "Invalid or expired code"})
        cache.delete(f"oauth_exchange:{google_id}")
        try:
            user = User.objects.get(id=user_id)
            user.update_last_login()
        except Exception:
            return self.send_error_response("user does not exists")
        return self.send_response(
            BaseLoginSerializer(user).data, action_code="GOOGLE_OAUTH_SUCCESS"
        )


class LogoutAPIView(AppAPIView):
    """Logout API view"""

    def post(self, request):
        """POST request for logout"""

        request.auth.delete()
        return self.send_response(
            {"message": "Logout successfully"}, action_code="LOGOUT_SUCCESS"
        )
