from apps.activity_logs.mixins import FileToolActivityLogMixin
from apps.common.mixins import NonAuthAPIViewMixin
from apps.common.views import AppAPIView
from apps.filetools.config import CONTENT_TYPES
from apps.filetools.serializers import CompressPdfSerializer
from apps.filetools.services import (
    GhostscriptNotFoundError,
    UnsupportedPdfError,
    compress_pdf,
)


class CompressPdfAPIView(FileToolActivityLogMixin, NonAuthAPIViewMixin, AppAPIView):

    serializer_class = CompressPdfSerializer
    tool_slug = "compress-pdf"

    def post(self, request):
        """
        Compress a PDF file using Ghostscript.

        Args:
            request: The HTTP request object

        Returns:
            The compressed PDF as a file response
        """

        serializer = self.get_valid_serializer()

        uploaded_file = serializer.validated_data["file"]
        compression_level = serializer.validated_data.get("compression_level", "medium")

        source_ext = self.get_file_type(uploaded_file)
        if source_ext is None:
            return self.send_error_response({"error": "Could not detect file type"})
        if source_ext != "pdf":
            return self.send_error_response(
                {"error": f"'{source_ext}' is not supported, only PDF is allowed"}
            )

        original_size = uploaded_file.size
        file_name = self.get_file_name(uploaded_file)

        try:
            result_bytes = compress_pdf(uploaded_file, compression_level)
        except GhostscriptNotFoundError as e:
            return self.send_error_response(
                {
                    "error": "PDF compression is temporarily unavailable",
                    "detail": str(e),
                }
            )
        except UnsupportedPdfError as e:
            return self.send_error_response({"error": str(e)})
        except Exception as e:
            return self.send_error_response(
                {"error": "An error occurred, please try again", "detail": str(e)}
            )

        if len(result_bytes) >= original_size:
            uploaded_file.seek(0)
            result_bytes = uploaded_file.read()

        compressed_size = len(result_bytes)
        reduction_pct = round((1 - compressed_size / original_size) * 100, 1)

        return self.send_file_response(
            result_bytes,
            filename=f"{file_name}.pdf",
            content_type=CONTENT_TYPES.get("pdf", "application/pdf"),
            extra_headers={
                "X-Original-Size": str(original_size),
                "X-Compressed-Size": str(compressed_size),
                "X-Reduction-Percent": str(reduction_pct),
            },
        )

    def get(self, request):
        """
        Get the filter metadata for the compress PDF view.

        Args:
            request: The HTTP request object

        Returns:
            The filter metadata as a response
        """

        serializer = self.serializer_class()
        return self.send_response(serializer.get_filter_meta())
