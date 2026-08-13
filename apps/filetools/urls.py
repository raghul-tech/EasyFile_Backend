from django.urls import path

from apps.filetools.views import ConvertFileAPIView

app_name = "filetools"

APP_URL_PREFIX = "filetools"

urlpatterns = [
    path(
        f"{APP_URL_PREFIX}/convert/", ConvertFileAPIView.as_view(), name="convert-file"
    ),
]
