from apps.common.mixins import NonAuthAPIViewMixin
from apps.common.views import AppAPIView
from apps.filetools.config import CONTENT_TYPES
from apps.filetools.serializers import ConvertImageSerializer, ResizeImageSerializer
from apps.filetools.services import convert_image, resize_image


class ConvertImageAPIView(NonAuthAPIViewMixin, AppAPIView):

    serializer_class = ConvertImageSerializer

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


class ResizeImageAPIView(NonAuthAPIViewMixin, AppAPIView):

    serializer_class = ResizeImageSerializer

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
