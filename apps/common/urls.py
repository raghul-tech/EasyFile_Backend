from django.urls import path

from apps.common.views import ServerStatusAPIView

urlpatterns = [
    path("server-status/", ServerStatusAPIView.as_view(), name="server-status"),
]
