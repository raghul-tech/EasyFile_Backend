from PIL import Image
from rest_framework import serializers

from apps.common.helpers import check_file_size
from apps.common.serializers import AppSerializer


class ImgToPdfSerializer(AppSerializer):

    file = serializers.FileField(validators=[check_file_size])

    def validate_file(self, value):
        """
        Validate that the uploaded file is an image.
        """

        try:
            Image.open(value)
            value.seek(0)
        except Exception:
            raise serializers.ValidationError("File must be a valid image.")
        return value
