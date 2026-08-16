import os
import platform
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path

SOFFICE_BINARY = "soffice.exe" if platform.system() == "Windows" else "soffice"


class UnsupportedExcelError(Exception):
    """Exception raised when Excel file cannot be converted to PDF"""

    pass


class LibreOfficeNotFoundError(Exception):
    """Exception raised when LibreOffice binary is not found"""

    pass


def convert_excel_to_pdf(uploaded_file):
    """
    Convert an Excel file to PDF using LibreOffice.

    Args:
        uploaded_file: Uploaded file object

    Returns:
        bytes: PDF file content

    Raises:
        UnsupportedExcelError: If conversion fails or file is unsupported
        LibreOfficeNotFoundError: If LibreOffice binary is not found
    """

    in_tmp = tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False)
    out_dir = tempfile.mkdtemp()
    profile_dir = os.path.join(tempfile.gettempdir(), f"lo_profile_{uuid.uuid4().hex}")

    try:
        uploaded_file.seek(0)
        in_tmp.write(uploaded_file.read())
        in_tmp.close()

        filter_data = '{"SinglePageSheets":{"type":"boolean","value":"true"}}'
        profile_uri = Path(profile_dir).as_uri()  # correctly formatted on any OS

        try:
            result = subprocess.run(
                [
                    SOFFICE_BINARY,
                    "--headless",
                    f"-env:UserInstallation={profile_uri}",
                    "--convert-to",
                    f"pdf:calc_pdf_Export:{filter_data}",
                    "--outdir",
                    out_dir,
                    in_tmp.name,
                ],
                capture_output=True,
                timeout=90,
            )
        except FileNotFoundError:
            raise LibreOfficeNotFoundError(
                f"LibreOffice binary '{SOFFICE_BINARY}' not found on PATH"
            )

        if result.returncode != 0:
            raise UnsupportedExcelError(
                f"LibreOffice failed to convert this file: "
                f"{result.stderr.decode(errors='ignore')[:300]}"
            )

        out_filename = os.path.splitext(os.path.basename(in_tmp.name))[0] + ".pdf"
        out_path = os.path.join(out_dir, out_filename)

        if not os.path.exists(out_path) or os.path.getsize(out_path) == 0:
            raise UnsupportedExcelError("Conversion produced an empty PDF")

        with open(out_path, "rb") as f:
            return f.read()

    finally:
        if os.path.exists(in_tmp.name):
            os.unlink(in_tmp.name)
        if os.path.exists(out_dir):
            shutil.rmtree(out_dir, ignore_errors=True)
        if os.path.exists(profile_dir):
            shutil.rmtree(profile_dir, ignore_errors=True)
