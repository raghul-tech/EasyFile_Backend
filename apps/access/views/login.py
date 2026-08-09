from apps.access.serializers import BaseLoginSerializer, LoginValidateSerializer
from apps.common.mixins import NonAuthAPIViewMixin
from apps.common.views import AppAPIView


class LoginAPIView(NonAuthAPIViewMixin, AppAPIView):

    serializer_class = LoginValidateSerializer

    def post(self, request, *args, **kwargs):
        """API endpoint for user login"""

        serializer = self.get_valid_serializer()
        user = serializer.validated_data.get("user")
        return self.send_response(BaseLoginSerializer(user).data)


class BaseInfoAPIView(AppAPIView):

    def get(self, request, *args, **kwargs):
        """API endpoint for base info"""

        user = self.get_user()
        return self.send_response(BaseLoginSerializer(user).data)
