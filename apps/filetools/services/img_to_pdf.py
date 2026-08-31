import io

from PIL import Image


def img_to_pdf(uploaded_file) -> bytes:
    """
    Convert an image to PDF.

    Args:
        uploaded_file: Uploaded file object

    Returns:
        BytesIO object containing the PDF
    """

    try:
        img = Image.open(uploaded_file)
    except Exception as e:
        raise Exception(f"Failed to open image: {str(e)}")

    # Convert RGBA to RGB for PDF compatibility
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    buffer = io.BytesIO()
    img.save(buffer, format="PDF")
    return buffer.getvalue()
