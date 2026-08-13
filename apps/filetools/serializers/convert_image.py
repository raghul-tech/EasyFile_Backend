from rest_framework import serializers

from apps.common.serializers import AppSerializer
from apps.filetools.config import ImageFormats


class ConvertImageSerializer(AppSerializer):

    file = serializers.FileField()
    target_ext = serializers.ChoiceField(choices=ImageFormats.choices)

    def validate_target_ext(self, value):
        """
        Validate and normalize the target extension.
        """

        return value.lower().strip(".")
