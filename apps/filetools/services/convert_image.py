import io

from PIL import Image

from apps.filetools.config import ImageFormats

ICO_SIZES = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]


def convert_image(uploaded_file, target_format: str) -> bytes:
    """
    Convert an image to the specified format.

    Args:
        uploaded_file: Uploaded file object
        target_format: Target format (e.g., "PNG", "JPEG", "WEBP", "BMP", "TIFF", "ICO")

    Returns:
        BytesIO object containing the converted image
    """

    try:
        img = Image.open(uploaded_file)
    except Exception as e:
        raise Exception(f"Failed to open image: {str(e)}")

    if target_format in (
        ImageFormats.jpeg,
        ImageFormats.jpg,
        ImageFormats.bmp,
    ) and img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    buffer = io.BytesIO()
    save_kwargs = {"format": target_format}

    if target_format == ImageFormats.png:
        save_kwargs["compress_level"] = 6

    elif target_format == ImageFormats.webp:
        save_kwargs["lossless"] = True
        save_kwargs["quality"] = 100

    elif target_format == ImageFormats.jpeg or target_format == ImageFormats.jpg:
        save_kwargs["quality"] = 100
        save_kwargs["subsampling"] = 0
        save_kwargs["format"] = "JPEG"

    elif target_format == ImageFormats.tiff:
        save_kwargs["compression"] = "tiff_lzw"

    elif target_format == ImageFormats.ico:
        max_dim = max(img.size)
        save_kwargs["sizes"] = [s for s in ICO_SIZES if s[0] <= max_dim] or [
            (max_dim, max_dim)
        ]

    img.save(buffer, **save_kwargs)
    return buffer.getvalue()
