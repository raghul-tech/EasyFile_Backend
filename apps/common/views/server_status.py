from apps.common.mixins import NonAuthAPIViewMixin
from apps.common.views import AppAPIView


class ServerStatusAPIView(NonAuthAPIViewMixin, AppAPIView):
    def get(self, *args, **kwargs):
        return self.send_response()
