from django.urls import path

from apps.filetools.views import ConvertImageAPIView

app_name = "filetools"

APP_URL_PREFIX = "filetools"

urlpatterns = [
    path(f"{APP_URL_PREFIX}/convert-img/", ConvertImageAPIView.as_view()),
]
