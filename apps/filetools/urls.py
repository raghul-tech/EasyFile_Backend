from django.urls import path

from apps.filetools.views import (
    CompressImageAPIView,
    CompressPdfAPIView,
    ConvertImageAPIView,
    ExcelToPdfAPIView,
    ExcelToPdfStatusAPIView,
    ImgToPdfAPIView,
    ResizeImageAPIView,
)

app_name = "filetools"

APP_URL_PREFIX = "filetools"

urlpatterns = [
    path(f"{APP_URL_PREFIX}/convert-img", ConvertImageAPIView.as_view()),
    path(f"{APP_URL_PREFIX}/resize-img", ResizeImageAPIView.as_view()),
    path(f"{APP_URL_PREFIX}/compress-img", CompressImageAPIView.as_view()),
    path(f"{APP_URL_PREFIX}/compress-pdf", CompressPdfAPIView.as_view()),
    path(f"{APP_URL_PREFIX}/img-to-pdf", ImgToPdfAPIView.as_view()),
    path(f"{APP_URL_PREFIX}/excel-to-pdf", ExcelToPdfAPIView.as_view()),
    path(
        f"{APP_URL_PREFIX}/excel-to-pdf/<str:task_id>",
        ExcelToPdfStatusAPIView.as_view(),
    ),
]
