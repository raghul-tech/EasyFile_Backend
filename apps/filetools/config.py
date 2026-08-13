SUPPORTED_CONVERSIONS = {
    ("jpg", "png"): "convert_jpg_to_png",
    ("png", "jpg"): "convert_png_to_jpg",
    ("jpg", "webp"): "convert_jpg_to_webp",
    ("xlsx", "pdf"): "convert_excel_to_pdf",
    # add more pairs as you build them
}

CONTENT_TYPES = {
    "pdf": "application/pdf",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "png": "image/png",
    "jpg": "image/jpeg",
    "webp": "image/webp",
}
