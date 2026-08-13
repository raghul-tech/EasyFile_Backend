from rest_framework import serializers

from apps.common.serializers import AppSerializer


class ConvertImageSerializer(AppSerializer):

    file = serializers.FileField()
    target_ext = serializers.CharField()

    def validate_target_ext(self, value):
        """
        Validate and normalize the target extension.
        """

        return value.lower().strip(".")
