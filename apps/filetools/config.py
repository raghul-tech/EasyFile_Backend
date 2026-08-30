import os

from django.conf import settings
from djchoices import ChoiceItem, DjangoChoices

os.makedirs(settings.MEDIA_ROOT, exist_ok=True)
EXCEL_TO_PDF_DIR = os.path.join(
    settings.MEDIA_ROOT,
    "tmp",
    "excel_to_pdf",
)

COMPRESS_PDF_DIR = os.path.join(
    settings.MEDIA_ROOT,
    "tmp",
    "compress_pdf",
)


class ImageFormats(DjangoChoices):
    jpg = ChoiceItem("jpg", "JPG")
    jpeg = ChoiceItem("jpeg", "JPEG")
    png = ChoiceItem("png", "PNG")
    webp = ChoiceItem("webp", "WEBP")
    bmp = ChoiceItem("bmp", "BMP")
    tiff = ChoiceItem("tiff", "TIFF")
    ico = ChoiceItem("ico", "ICO")


CONTENT_TYPES = {
    "pdf": "application/pdf",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "png": "image/png",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "webp": "image/webp",
    "bmp": "image/bmp",
    "gif": "image/gif",
    "tiff": "image/tiff",
    "ico": "image/x-icon",
}


class ResizeUnits(DjangoChoices):

    px = ChoiceItem("px", "Pixels")
    percent = ChoiceItem("percent", "Percentage")


class CompressLevels(DjangoChoices):
    low = ChoiceItem("low", "Low")
    medium = ChoiceItem("medium", "Medium")
    high = ChoiceItem("high", "High")


class CompressLevelsQuality(DjangoChoices):
    low = ChoiceItem(80, "Low")
    medium = ChoiceItem(60, "Medium")
    high = ChoiceItem(35, "High")


GS_QUALITY_PRESETS = {
    "low": "/prepress",
    "medium": "/ebook",
    "high": "/screen",
}
