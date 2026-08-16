import os
import platform
import subprocess
import tempfile

from apps.filetools.config import GS_QUALITY_PRESETS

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

    Args:
        uploaded_file: The uploaded PDF file
        compression_level: The compression level (low, medium, high)

    Returns:
        The compressed PDF as bytes
    """

    preset = GS_QUALITY_PRESETS.get(compression_level, "/ebook")

    in_tmp = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False)
    out_path = in_tmp.name + "_out.pdf"

    try:
        uploaded_file.seek(0)
        in_tmp.write(uploaded_file.read())
        in_tmp.close()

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
                    f"-sOutputFile={out_path}",
                    in_tmp.name,
                ],
                capture_output=True,
                timeout=60,
            )
        except FileNotFoundError:
            raise GhostscriptNotFoundError(
                f"Ghostscript binary '{GS_BINARY}' not found on PATH"
            )

        if result.returncode != 0:
            raise UnsupportedPdfError(
                f"Ghostscript failed to process this PDF: "
                f"{result.stderr.decode(errors='ignore')[:300]}"
            )

        if not os.path.exists(out_path) or os.path.getsize(out_path) == 0:
            raise UnsupportedPdfError("Ghostscript produced an empty output file")

        with open(out_path, "rb") as f:
            return f.read()

    finally:
        if os.path.exists(in_tmp.name):
            os.unlink(in_tmp.name)
        if os.path.exists(out_path):
            os.unlink(out_path)
