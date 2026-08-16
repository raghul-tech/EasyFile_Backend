from apps.common.mixins import NonAuthAPIViewMixin
from apps.common.views import AppAPIView
from apps.filetools.config import CONTENT_TYPES
from apps.filetools.serializers import ExcelToPdfSerializer
from apps.filetools.services import (
    LibreOfficeNotFoundError,
    UnsupportedExcelError,
    convert_excel_to_pdf,
)


class ExcelToPdfAPIView(NonAuthAPIViewMixin, AppAPIView):

    serializer_class = ExcelToPdfSerializer

    def post(self, request):
        """
        Convert an Excel file to PDF using LibreOffice headless.
        """

        serializer = self.get_valid_serializer()
        uploaded_file = serializer.validated_data["file"]
        source_ext = self.get_file_type(uploaded_file)
        if source_ext is None:
            return self.send_error_response({"error": "Could not detect file type"})
        file_name = self.get_file_name(uploaded_file)
        try:
            result_bytes = convert_excel_to_pdf(uploaded_file)
        except LibreOfficeNotFoundError as e:
            return self.send_error_response(
                {
                    "error": "Excel to PDF conversion is temporarily unavailable",
                    "detail": str(e),
                }
            )
        except UnsupportedExcelError as e:
            return self.send_error_response({"error": str(e)})
        except Exception as e:
            return self.send_error_response(
                {"error": "An error occurred, please try again", "detail": str(e)}
            )

        return self.send_file_response(
            result_bytes,
            filename=f"{file_name}.pdf",
            content_type=CONTENT_TYPES.get("pdf", "application/pdf"),
            extra_headers={"X-Source-Ext": source_ext},
        )
