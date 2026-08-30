from apps.activity_logs.mixins import FileToolActivityLogMixin
from apps.common.mixins import NonAuthAPIViewMixin
from apps.common.views import AppAPIView
from apps.filetools.config import CONTENT_TYPES, ImageFormats
from apps.filetools.serializers import ResizeImageSerializer
from apps.filetools.services import resize_image


class ResizeImageAPIView(FileToolActivityLogMixin, NonAuthAPIViewMixin, AppAPIView):

    serializer_class = ResizeImageSerializer
    tool_slug = "resize-image"

    def post(self, request):
        """
        Resize an image file.
        """

        serializer = self.get_valid_serializer()

        uploaded_file = serializer.validated_data["file"]
        width = serializer.validated_data.get("width")
        height = serializer.validated_data.get("height")
        unit = serializer.validated_data["unit"]
        maintain_aspect_ratio = serializer.validated_data["maintain_aspect_ratio"]

        source_ext = self.get_file_type(uploaded_file)
        if source_ext is None:
            return self.send_error_response({"error": "Could not detect file type"})
        if source_ext not in [choice for choice, _ in ImageFormats.choices]:
            return self.send_error_response(
                {"error": f"'{source_ext}' is not a supported image format"}
            )

        file_name = self.get_file_name(uploaded_file)
        try:
            result_bytes = resize_image(
                uploaded_file, width, height, unit, maintain_aspect_ratio
            )
        except Exception as e:
            return self.send_error_response(
                {"error": "An error occurred, please try again", "detail": str(e)}
            )
        return self.send_file_response(
            result_bytes,
            filename=f"{file_name}.{source_ext}",
            content_type=CONTENT_TYPES.get(source_ext, "application/octet-stream"),
        )

    def get(self, request):
        """
        Get the filter metadata for the resize image API.
        """

        serializer = self.serializer_class()
        return self.send_response(serializer.get_filter_meta())
