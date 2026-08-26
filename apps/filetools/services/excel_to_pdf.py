import os
import platform
import shutil
import subprocess
import uuid
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Alignment
from openpyxl.worksheet.page import PageMargins

from apps.filetools.config import EXCEL_TO_PDF_DIR

SOFFICE_BINARY = "soffice.exe" if platform.system() == "Windows" else "soffice"

os.makedirs(EXCEL_TO_PDF_DIR, exist_ok=True)


class ExcelToPdfError(Exception):
    """Raised when Excel to PDF conversion fails."""

    pass


def prepare_excel_for_pdf(input_path):
    """
    Configure the Excel workbook for clean PDF printing.
    """

    workbook = load_workbook(input_path)

    for worksheet in workbook.worksheets:

        # Landscape
        worksheet.page_setup.orientation = "landscape"

        # A4
        worksheet.page_setup.paperSize = worksheet.PAPERSIZE_A4

        # Fit all columns to one page wide.
        # Height can span multiple pages.
        worksheet.sheet_properties.pageSetUpPr.fitToPage = True
        worksheet.page_setup.fitToWidth = 1
        worksheet.page_setup.fitToHeight = 0

        # Reasonable margins.
        worksheet.page_margins = PageMargins(
            left=0.25,
            right=0.25,
            top=0.5,
            bottom=0.5,
            header=0.2,
            footer=0.2,
        )

        # Repeat the first row on every printed page.
        worksheet.print_title_rows = "1:1"

        # Center horizontally.
        worksheet.print_options.horizontalCentered = True

        # Make text wrap.
        for row in worksheet.iter_rows():
            for cell in row:
                if cell.value is not None:
                    cell.alignment = Alignment(
                        horizontal=cell.alignment.horizontal or "left",
                        vertical="top",
                        wrap_text=True,
                    )

        # Prevent very long descriptions from creating
        # absurdly wide columns.
        if worksheet.max_column >= 8:
            worksheet.column_dimensions["A"].width = 18
            worksheet.column_dimensions["B"].width = 30
            worksheet.column_dimensions["C"].width = 22
            worksheet.column_dimensions["D"].width = 22
            worksheet.column_dimensions["E"].width = 20
            worksheet.column_dimensions["F"].width = 15
            worksheet.column_dimensions["G"].width = 16
            worksheet.column_dimensions["H"].width = 45

        # Set print area to the actual used range.
        cell_coordinate = worksheet.cell(
            worksheet.max_row,
            worksheet.max_column,
        ).coordinate
        worksheet.print_area = f"A1:{cell_coordinate}"

    output_path = os.path.join(
        EXCEL_TO_PDF_DIR,
        f"prepared_{uuid.uuid4().hex}.xlsx",
    )

    workbook.save(output_path)

    return output_path


def convert_excel_to_pdf(input_path):

    prepared_excel = None
    profile_dir = os.path.join(
        EXCEL_TO_PDF_DIR,
        f"lo_profile_{uuid.uuid4().hex}",
    )
    os.makedirs(EXCEL_TO_PDF_DIR, exist_ok=True)
    os.makedirs(profile_dir, exist_ok=True)

    try:
        prepared_excel = prepare_excel_for_pdf(input_path)

        profile_uri = Path(profile_dir).as_uri()

        result = subprocess.run(
            [
                SOFFICE_BINARY,
                "--headless",
                f"-env:UserInstallation={profile_uri}",
                "--convert-to",
                "pdf",
                "--outdir",
                EXCEL_TO_PDF_DIR,
                prepared_excel,
            ],
            capture_output=True,
            timeout=120,
            check=False,
        )

        stdout = result.stdout.decode(errors="ignore")
        stderr = result.stderr.decode(errors="ignore")

        if result.returncode != 0:
            raise ExcelToPdfError(f"LibreOffice conversion failed: " f"{stderr[:500]}")

        output_path = os.path.join(
            EXCEL_TO_PDF_DIR,
            f"{Path(prepared_excel).stem}.pdf",
        )

        if not os.path.exists(output_path):
            raise ExcelToPdfError(
                "LibreOffice did not generate a PDF. " f"Output: {stdout[:500]}"
            )

        if os.path.getsize(output_path) == 0:
            raise ExcelToPdfError("Generated PDF is empty.")

        return output_path

    except FileNotFoundError as e:
        raise ExcelToPdfError(str(e))

    finally:

        if prepared_excel and os.path.exists(prepared_excel):
            os.unlink(prepared_excel)

        if os.path.exists(profile_dir):
            shutil.rmtree(
                profile_dir,
                ignore_errors=True,
            )
