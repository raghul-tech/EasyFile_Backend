import os
import uuid

from celery.result import AsyncResult
from django.conf import settings

from apps.common.mixins import NonAuthAPIViewMixin
from apps.common.views import AppAPIView
from apps.filetools.serializers import ExcelToPdfSerializer
from apps.filetools.tasks import convert_excel_to_pdf_task

UPLOAD_DIR = os.path.join(
    settings.MEDIA_ROOT,
    "tmp",
    "excel_to_pdf",
)

os.makedirs(UPLOAD_DIR, exist_ok=True)


class ExcelToPdfAPIView(NonAuthAPIViewMixin, AppAPIView):
    """
    Convert an Excel file to PDF.
    """

    serializer_class = ExcelToPdfSerializer

    def post(self, request):
        """
        Convert an Excel file to PDF.
        """

        serializer = self.get_valid_serializer()
        uploaded_file = serializer.validated_data["file"]

        extension = os.path.splitext(uploaded_file.name)[1].lower()

        job_id = uuid.uuid4().hex

        input_path = os.path.join(
            UPLOAD_DIR,
            f"{job_id}{extension}",
        )

        try:
            with open(input_path, "wb") as destination:
                for chunk in uploaded_file.chunks():
                    destination.write(chunk)

            task = convert_excel_to_pdf_task.delay(input_path)

        except Exception as exc:
            if os.path.exists(input_path):
                os.unlink(input_path)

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


class ExcelToPdfStatusAPIView(NonAuthAPIViewMixin, AppAPIView):
    """
    Get the status of an Excel to PDF conversion task.
    """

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

        if result.state == "FAILURE":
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
            return self.send_error_response(
                {
                    "error": "PDF output path was not returned.",
                }
            )

        if not os.path.exists(output_path):
            return self.send_error_response(
                {
                    "error": "Generated PDF is no longer available.",
                }
            )

        try:
            with open(output_path, "rb") as pdf_file:
                pdf_bytes = pdf_file.read()

            return self.send_file_response(
                pdf_bytes,
                filename="converted.pdf",
                content_type="application/pdf",
            )

        finally:
            if os.path.exists(output_path):
                os.unlink(output_path)
