import io

from PIL import Image, ImageOps, ImageSequence

from apps.filetools.config import CompressLevels, ImageFormats, ResizeUnits

ICO_SIZES = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]


def convert_image(uploaded_file, target_format: str) -> bytes:
    """
    target_format: any Pillow format name from FORMAT_MAP's values,
    e.g. "PNG" | "JPEG" | "WEBP" | "BMP" | "TIFF" | "ICO"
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

    elif target_format == ImageFormats.tiff:
        save_kwargs["compression"] = "tiff_lzw"

    elif target_format == ImageFormats.ico:
        max_dim = max(img.size)
        save_kwargs["sizes"] = [s for s in ICO_SIZES if s[0] <= max_dim] or [
            (max_dim, max_dim)
        ]

    img.save(buffer, **save_kwargs)
    return buffer.getvalue()


def _compute_target_size(
    orig_width, orig_height, width, height, unit, maintain_aspect_ratio
):
    """
    Compute the target size for resizing an image.

    Args:
        orig_width: Original image width
        orig_height: Original image height
        width: Target width (can be None)
        height: Target height (can be None)
        unit: Unit of measurement ("percent" or "px")
        maintain_aspect_ratio: Whether to maintain aspect ratio

    Returns:
        Tuple of (target_width, target_height) as integers
    """

    if unit == ResizeUnits.percent:
        target_width = round(orig_width * (width / 100)) if width else None
        target_height = round(orig_height * (height / 100)) if height else None
    else:
        target_width = width
        target_height = height

    if maintain_aspect_ratio:
        if target_width and not target_height:
            ratio = target_width / orig_width
            target_height = max(1, round(orig_height * ratio))
        elif target_height and not target_width:
            ratio = target_height / orig_height
            target_width = max(1, round(orig_width * ratio))
        elif target_width and target_height:
            # fit inside the given box, keep proportions
            ratio = min(target_width / orig_width, target_height / orig_height)
            target_width = max(1, round(orig_width * ratio))
            target_height = max(1, round(orig_height * ratio))
    else:
        target_width = target_width or orig_width
        target_height = target_height or orig_height

    return max(1, int(target_width)), max(1, int(target_height))


def _resize_frame(frame, size):
    """
    Resize a single frame of an animated image.

    Args:
        frame: PIL Image object representing a single frame
        size: Target size as (width, height) tuple

    Returns:
        Resized PIL Image object
    """

    frame = ImageOps.exif_transpose(frame)
    return frame.resize(size, Image.LANCZOS)


def resize_image(uploaded_file, width, height, unit, maintain_aspect_ratio):
    """
    Resize an image to the specified dimensions.

    Args:
        uploaded_file: Uploaded file object
        width: Target width (can be None)
        height: Target height (can be None)
        unit: Unit of measurement ("percent" or "px")
        maintain_aspect_ratio: Whether to maintain aspect ratio

    Returns:
        BytesIO object containing the resized image
    """

    image = Image.open(uploaded_file)
    fmt = (image.format or "PNG").upper()
    orig_width, orig_height = image.size

    target_size = _compute_target_size(
        orig_width, orig_height, width, height, unit, maintain_aspect_ratio
    )

    output = io.BytesIO()

    # animated formats: resize every frame, preserve animation
    if fmt in ("GIF", "WEBP") and getattr(image, "is_animated", False):
        frames = []
        durations = []
        for frame in ImageSequence.Iterator(image):
            resized = _resize_frame(frame.convert("RGBA"), target_size)
            frames.append(resized)
            durations.append(frame.info.get("duration", 100))

        save_kwargs = {
            "format": fmt,
            "save_all": True,
            "append_images": frames[1:],
            "duration": durations,
            "loop": image.info.get("loop", 0),
            "disposal": 2,
        }
        if fmt == "GIF":
            frames[0] = frames[0].convert("P", palette=Image.ADAPTIVE)
            frames[1:] = [f.convert("P", palette=Image.ADAPTIVE) for f in frames[1:]]
        frames[0].save(output, **save_kwargs)
        return output.getvalue()

    # static image path
    resized = _resize_frame(image, target_size)

    if fmt == "JPEG" and resized.mode in ("RGBA", "P", "LA"):
        resized = resized.convert("RGB")

    save_kwargs = {}
    if fmt == "JPEG":
        save_kwargs["quality"] = 95
        save_kwargs["optimize"] = True
    elif fmt == "PNG":
        save_kwargs["optimize"] = True

    resized.save(output, format=fmt, **save_kwargs)
    return output.getvalue()


LEVEL_TO_QUALITY = {
    CompressLevels.low: 80,
    CompressLevels.medium: 60,
    CompressLevels.high: 35,
}

LEVEL_TO_PNG_COMPRESS = {
    CompressLevels.low: 6,
    CompressLevels.medium: 8,
    CompressLevels.high: 9,
}


def _resolve_quality(compression_level, quality):
    """
    Resolve the quality value based on compression level and explicit quality parameter.

    Args:
        compression_level: The compression level (low, medium, high)
        quality: Explicit quality value (1-95 for JPEG, 0-9 for PNG)

    Returns:
        The resolved quality value
    """

    if quality is not None:
        return quality
    return LEVEL_TO_QUALITY.get(compression_level, 60)


def compress_image(uploaded_file, compression_level="medium", quality=None):
    """
    Compress an image file based on the specified compression level and quality.

    Args:
        uploaded_file: The uploaded image file
        compression_level: The compression level (low, medium, high)
        quality: Explicit quality value (1-95 for JPEG, 0-9 for PNG)

    Returns:
        The compressed image as bytes
    """

    image = Image.open(uploaded_file)
    fmt = (image.format or "PNG").upper()
    image = ImageOps.exif_transpose(image)

    resolved_quality = _resolve_quality(compression_level, quality)
    output = io.BytesIO()

    # animated formats — recompress every frame, keep animation & pixel size
    if (
        fmt in ("GIF", "WEBP")
        and getattr(uploaded_file, "is_animated", False) is not False
        and getattr(image, "is_animated", False)
    ):
        frames = []
        durations = []
        image.seek(0)
        for frame in ImageSequence.Iterator(image):
            frames.append(frame.convert("RGBA"))
            durations.append(frame.info.get("duration", 100))

        save_kwargs = {
            "format": fmt,
            "save_all": True,
            "append_images": frames[1:],
            "duration": durations,
            "loop": image.info.get("loop", 0),
            "disposal": 2,
        }
        if fmt == "GIF":
            frames = [f.convert("P", palette=Image.ADAPTIVE) for f in frames]
        else:  # WEBP
            save_kwargs["quality"] = resolved_quality
            save_kwargs["method"] = 6

        frames[0].save(
            output,
            **{k: v for k, v in save_kwargs.items() if k != "append_images"}
            | {"append_images": frames[1:]},
        )
        return output.getvalue()

    if fmt == "JPEG" and image.mode in ("RGBA", "P", "LA"):
        image = image.convert("RGB")

    save_kwargs = {"format": fmt}

    if fmt in ("JPEG", "MPO"):
        save_kwargs.update(
            format="JPEG",
            quality=resolved_quality,
            optimize=True,
            progressive=True,
        )
    elif fmt == "WEBP":
        save_kwargs.update(
            quality=resolved_quality,
            method=6,
        )
    elif fmt == "PNG":
        compress_level = LEVEL_TO_PNG_COMPRESS.get(compression_level, 8)
        save_kwargs.update(optimize=True, compress_level=compress_level)
        if compression_level == CompressLevels.high and image.mode in ("RGB", "RGBA"):
            has_alpha = image.mode == "RGBA"
            image = image.convert("RGBA") if has_alpha else image.convert("RGB")
            image = image.quantize(colors=256, method=Image.MEDIANCUT)
    elif fmt == "BMP":
        pass
    else:
        save_kwargs.update(optimize=True)

    image.save(output, **save_kwargs)
    return output.getvalue()
