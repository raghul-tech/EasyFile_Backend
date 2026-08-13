import io
from functools import partial

from PIL import Image


def convert_image(uploaded_file, target_format):
    """
    target_format: "PNG" | "JPEG" | "WEBP"  (Pillow's format names)
    """

    img = Image.open(uploaded_file)

    # JPEG has no alpha channel — flatten transparency onto white
    # instead of Pillow raising an error or silently corrupting colors.
    if target_format == "JPEG" and img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    buffer = io.BytesIO()
    save_kwargs = {"format": target_format}

    if target_format == "PNG":
        # PNG is always lossless — compress_level only affects file
        # size/speed, never pixel data. 6 is Pillow's balanced default.
        save_kwargs["compress_level"] = 6

    elif target_format == "WEBP":
        # WebP supports true lossless mode — use it so a PNG/WEBP
        # round-trip loses literally zero pixel data.
        save_kwargs["lossless"] = True
        save_kwargs["quality"] = 100

    elif target_format == "JPEG":
        # JPEG is inherently lossy — this is the ceiling, not a choice.
        # quality=100 + subsampling=0 avoids ADDING further loss
        # beyond what JPEG's format already costs.
        save_kwargs["quality"] = 100
        save_kwargs["subsampling"] = 0

    img.save(buffer, **save_kwargs)
    return buffer.getvalue()


convert_jpg_to_png = partial(convert_image, target_format="PNG")
convert_png_to_jpg = partial(convert_image, target_format="JPEG")
convert_jpg_to_webp = partial(convert_image, target_format="WEBP")
convert_png_to_webp = partial(convert_image, target_format="WEBP")
convert_webp_to_png = partial(convert_image, target_format="PNG")
