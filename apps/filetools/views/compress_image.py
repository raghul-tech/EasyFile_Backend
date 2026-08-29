from apps.activity_logs.mixins import FileToolActivityLogMixin
from apps.common.mixins import NonAuthAPIViewMixin
from apps.common.views import AppAPIView
from apps.filetools.config import CONTENT_TYPES, CompressLevels, ImageFormats
from apps.filetools.serializers import CompressImageSerializer
from apps.filetools.services import compress_image


class CompressImageAPIView(FileToolActivityLogMixin, NonAuthAPIViewMixin, AppAPIView):

    serializer_class = CompressImageSerializer
    tool_slug = "compress-image"

    def post(self, request):
        """
        Compress an image file.
        Accepts: file, compression_level, quality
        Returns: compressed image file
        """

        serializer = self.get_valid_serializer()

        uploaded_file = serializer.validated_data["file"]
        compression_level = serializer.validated_data.get(
            "compression_level", CompressLevels.medium
        )
        quality = serializer.validated_data.get("quality")

        source_ext = self.get_file_type(uploaded_file)
        if source_ext is None:
            return self.send_error_response({"error": "Could not detect file type"})
        if source_ext not in [choice for choice, _ in ImageFormats.choices]:
            return self.send_error_response(
                {"error": f"'{source_ext}' is not a supported image format"}
            )

        original_size = uploaded_file.size
        file_name = self.get_file_name(uploaded_file)

        try:
            result_bytes = compress_image(uploaded_file, compression_level, quality)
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
            filename=f"{file_name}.{source_ext}",
            content_type=CONTENT_TYPES.get(source_ext, "application/octet-stream"),
            extra_headers={
                "X-Original-Size": str(original_size),
                "X-Compressed-Size": str(compressed_size),
                "X-Reduction-Percent": str(reduction_pct),
            },
        )

    def get(self, request):
        """
        Get the filter metadata for the compress image API.
        """

        serializer = self.serializer_class()
        return self.send_response(serializer.get_filter_meta())
