from django.urls import path

from apps.common.views import RobotsTxtView, ServerStatusAPIView

urlpatterns = [
    path("server-status/", ServerStatusAPIView.as_view(), name="server-status"),
    path("robots.txt", RobotsTxtView.as_view(), name="robots.txt"),
]
