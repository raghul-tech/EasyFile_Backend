from apps.filetools.services import (
    convert_jpg_to_png,
    convert_jpg_to_webp,
    convert_png_to_jpg,
    convert_png_to_webp,
    convert_webp_to_png,
)

SUPPORTED_CONVERSIONS = {
    ("jpg", "png"): convert_jpg_to_png,
    ("jpeg", "png"): convert_jpg_to_png,
    ("jpg", "webp"): convert_jpg_to_webp,
    ("jpeg", "webp"): convert_jpg_to_webp,
    ("png", "jpg"): convert_png_to_jpg,
    ("png", "jpeg"): convert_png_to_jpg,
    ("png", "webp"): convert_png_to_webp,
    ("webp", "png"): convert_webp_to_png,
}

CONTENT_TYPES = {
    "pdf": "application/pdf",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "png": "image/png",
    "jpg": "image/jpeg",
    "webp": "image/webp",
}
