import os
import platform
import subprocess
import uuid

from apps.filetools.config import COMPRESS_PDF_DIR, GS_QUALITY_PRESETS

GS_BINARY = "gswin64c" if platform.system() == "Windows" else "gs"


class UnsupportedPdfError(Exception):
    """Exception raised when PDF cannot be processed by Ghostscript."""

    pass


class GhostscriptNotFoundError(Exception):
    """Exception raised when Ghostscript binary is not found."""

    pass


def compress_pdf(uploaded_file, compression_level="medium"):
    """
    Compress a PDF file using Ghostscript.

    All temporary files are created inside COMPRESS_PDF_DIR.

    Args:
        uploaded_file: The uploaded PDF file
        compression_level: The compression level (low, medium, high)

    Returns:
        The compressed PDF as bytes
    """

    preset = GS_QUALITY_PRESETS.get(
        compression_level,
        "/ebook",
    )

    os.makedirs(COMPRESS_PDF_DIR, exist_ok=True)

    job_id = uuid.uuid4().hex

    input_path = os.path.join(
        COMPRESS_PDF_DIR,
        f"{job_id}.pdf",
    )

    output_path = os.path.join(
        COMPRESS_PDF_DIR,
        f"{job_id}_compressed.pdf",
    )

    try:
        # Save uploaded PDF inside COMPRESS_PDF_DIR.
        uploaded_file.seek(0)

        with open(input_path, "wb") as input_file:
            for chunk in uploaded_file.chunks():
                input_file.write(chunk)

        try:
            result = subprocess.run(
                [
                    GS_BINARY,
                    "-sDEVICE=pdfwrite",
                    "-dCompatibilityLevel=1.4",
                    f"-dPDFSETTINGS={preset}",
                    "-dNOPAUSE",
                    "-dQUIET",
                    "-dBATCH",
                    "-dSAFER",
                    f"-sOutputFile={output_path}",
                    input_path,
                ],
                capture_output=True,
                timeout=60,
                check=False,
            )

        except FileNotFoundError:
            raise GhostscriptNotFoundError(
                f"Ghostscript binary '{GS_BINARY}' not found on PATH"
            )

        if result.returncode != 0:
            raise UnsupportedPdfError(
                "Ghostscript failed to process this PDF: "
                f"{result.stderr.decode(errors='ignore')[:300]}"
            )

        if not os.path.exists(output_path) or os.path.getsize(output_path) == 0:
            raise UnsupportedPdfError("Ghostscript produced an empty output file")

        with open(output_path, "rb") as output_file:
            return output_file.read()

    finally:
        # Delete uploaded PDF.
        if os.path.exists(input_path):
            os.unlink(input_path)

        # Delete compressed PDF.
        if os.path.exists(output_path):
            os.unlink(output_path)
