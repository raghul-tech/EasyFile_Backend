from apps.activity_logs.mixins import FileToolActivityLogMixin
from apps.common.mixins import NonAuthAPIViewMixin
from apps.common.views import AppAPIView
from apps.filetools.config import CONTENT_TYPES
from apps.filetools.serializers import ImgToPdfSerializer
from apps.filetools.services import img_to_pdf


class ImgToPdfAPIView(FileToolActivityLogMixin, NonAuthAPIViewMixin, AppAPIView):

    serializer_class = ImgToPdfSerializer
    tool_slug = "img-to-pdf"

    def post(self, request):

        serializer = self.get_valid_serializer()

        uploaded_file = serializer.validated_data["file"]

        source_ext = self.get_file_type(uploaded_file)
        if source_ext is None:
            return self.send_error_response({"error": "Could not detect file type"})

        file_name = self.get_file_name(uploaded_file)
        try:
            result_bytes = img_to_pdf(uploaded_file)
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
