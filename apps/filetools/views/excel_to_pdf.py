import os
import uuid

from celery.result import AsyncResult

from apps.activity_logs.mixins import FileToolActivityLogMixin
from apps.common.mixins import NonAuthAPIViewMixin
from apps.common.views import AppAPIView
from apps.filetools.config import EXCEL_TO_PDF_DIR
from apps.filetools.serializers import ExcelToPdfSerializer
from apps.filetools.tasks import convert_excel_to_pdf_task


class ExcelToPdfAPIView(FileToolActivityLogMixin, NonAuthAPIViewMixin, AppAPIView):
    """
    Convert an Excel file to PDF.
    """

    serializer_class = ExcelToPdfSerializer
    tool_slug = "excel-to-pdf"

    def post(self, request):
        """
        Convert an Excel file to PDF.
        """

        serializer = self.get_valid_serializer()
        uploaded_file = serializer.validated_data["file"]
        self._activity_log_should_log = False
        extension = os.path.splitext(uploaded_file.name)[1].lower()

        job_id = uuid.uuid4().hex

        os.makedirs(EXCEL_TO_PDF_DIR, exist_ok=True)

        input_path = os.path.join(
            EXCEL_TO_PDF_DIR,
            f"{job_id}{extension}",
        )
        file_data = {
            "file_name": getattr(uploaded_file, "name", None),
            "file_size": getattr(uploaded_file, "size", None),
        }

        try:
            with open(input_path, "wb") as destination:
                for chunk in uploaded_file.chunks():
                    destination.write(chunk)

            task = convert_excel_to_pdf_task.delay(input_path, **file_data)

        except Exception as exc:
            if os.path.exists(input_path):
                os.unlink(input_path)
            self.set_file_metadata(
                name=file_data.get("file_name"),
                size=file_data.get("file_size"),
                ext="xlsx",
            )
            self._activity_log_should_log = True
            return self.send_error_response(
                {
                    "error": str(exc),
                }
            )

        return self.send_response(
            {
                "task_id": task.id,
                "status": "processing",
            }
        )


class ExcelToPdfStatusAPIView(
    FileToolActivityLogMixin, NonAuthAPIViewMixin, AppAPIView
):
    """
    Get the status of an Excel to PDF conversion task.
    """

    tool_slug = "excel-to-pdf"

    def get(self, request, task_id):
        """
        Get the status of an Excel to PDF conversion task.
        """

        result = AsyncResult(task_id)

        if result.state in {"PENDING", "STARTED"}:
            return self.send_response(
                {
                    "status": "processing",
                }
            )
        file_name = result.result.get("file_name")
        file_size = result.result.get("file_size")
        if result.state == "FAILURE":
            self.set_file_metadata(name=file_name, size=file_size, ext="xlsx")
            self._activity_log_should_log = True
            return self.send_error_response(
                {
                    "error": "Excel to PDF conversion failed.",
                    "detail": str(result.result),
                }
            )

        if result.state != "SUCCESS":
            return self.send_response(
                {
                    "status": result.state.lower(),
                }
            )

        output_path = result.result.get("output_path")

        if not output_path:
            self.set_file_metadata(name=file_name, size=file_size, ext="xlsx")
            self._activity_log_should_log = True
            return self.send_error_response(
                {
                    "error": "PDF output path was not returned.",
                }
            )

        if not os.path.exists(output_path):
            self.set_file_metadata(name=file_name, size=file_size, ext="xlsx")
            self._activity_log_should_log = True
            return self.send_error_response(
                {
                    "error": "Generated PDF is no longer available.",
                }
            )

        try:
            with open(output_path, "rb") as pdf_file:
                pdf_bytes = pdf_file.read()
            self.set_file_metadata(name=file_name, size=file_size, ext="xlsx")
            self._activity_log_should_log = True
            return self.send_file_response(
                pdf_bytes,
                filename=file_name,
                content_type="application/pdf",
            )

        finally:
            if os.path.exists(output_path):
                os.unlink(output_path)
