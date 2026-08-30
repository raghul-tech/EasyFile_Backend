import os

from celery import shared_task

from apps.filetools.services.excel_to_pdf import (
    ExcelToPdfError,
    convert_excel_to_pdf,
)


@shared_task
def convert_excel_to_pdf_task(input_path, **filedata):
    """
    Convert an Excel file to PDF in the background.
    """

    try:
        output_path = convert_excel_to_pdf(input_path)

        return {
            "status": "success",
            "output_path": output_path,
            **filedata,
        }

    except ExcelToPdfError as exc:
        raise RuntimeError(str(exc))

    finally:
        if os.path.exists(input_path):
            os.unlink(input_path)
