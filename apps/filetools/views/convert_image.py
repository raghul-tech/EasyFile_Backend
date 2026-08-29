from apps.activity_logs.mixins import FileToolActivityLogMixin
from apps.common.mixins import NonAuthAPIViewMixin
from apps.common.views import AppAPIView
from apps.filetools.config import CONTENT_TYPES
from apps.filetools.serializers import ConvertImageSerializer
from apps.filetools.services import convert_image


class ConvertImageAPIView(FileToolActivityLogMixin, NonAuthAPIViewMixin, AppAPIView):

    serializer_class = ConvertImageSerializer
    tool_slug = "convert-image"

    def post(self, request):

        serializer = self.get_valid_serializer()

        uploaded_file = serializer.validated_data["file"]
        target_ext = serializer.validated_data["target_ext"]

        source_ext = self.get_file_type(uploaded_file)
        if source_ext is None:
            return self.send_error_response({"error": "Could not detect file type"})
        if source_ext == target_ext:
            return self.send_error_response(
                {"error": "File format and target format are the same"}
            )

        file_name = self.get_file_name(uploaded_file)
        try:
            result_bytes = convert_image(uploaded_file, target_ext)
        except Exception as e:
            return self.send_error_response(
                {"error": "An error occurred, please try again", "detail": str(e)}
            )
        return self.send_file_response(
            result_bytes,
            filename=f"{file_name}.{target_ext}",
            content_type=CONTENT_TYPES.get(target_ext, "application/octet-stream"),
            extra_headers={"X-Source-Ext": source_ext},
        )

    def get(self, request):
        """
        Get the filter metadata for the convert image API.
        """

        serializer = self.serializer_class()
        return self.send_response(serializer.get_filter_meta())
