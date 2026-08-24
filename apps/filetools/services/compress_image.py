import io

from PIL import Image, ImageOps, ImageSequence

from apps.filetools.config import CompressLevels, CompressLevelsQuality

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
    return CompressLevelsQuality.get(compression_level, 60)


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
            if image.mode == "RGBA":
                image = image.quantize(colors=256, method=Image.FASTOCTREE)
            else:
                image = image.convert("RGB")
                image = image.quantize(colors=256, method=Image.MEDIANCUT)
    elif fmt == "BMP":
        pass
    else:
        save_kwargs.update(optimize=True)

    image.save(output, **save_kwargs)
    return output.getvalue()
