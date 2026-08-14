from django.urls import path

from apps.filetools.views import ConvertImageAPIView, ResizeImageAPIView

app_name = "filetools"

APP_URL_PREFIX = "filetools"

urlpatterns = [
    path(f"{APP_URL_PREFIX}/convert-img/", ConvertImageAPIView.as_view()),
    path(f"{APP_URL_PREFIX}/resize-img/", ResizeImageAPIView.as_view()),
]
