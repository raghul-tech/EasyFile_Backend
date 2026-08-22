from rest_framework import serializers

from apps.common.helpers import check_file_size
from apps.common.serializers import AppSerializer
from apps.filetools.config import CompressLevels


class CompressPdfSerializer(AppSerializer):
    """
    Serializer for compressing PDF files.
    """

    file = serializers.FileField(validators=[check_file_size])
    compression_level = serializers.ChoiceField(
        choices=CompressLevels.choices, default=CompressLevels.medium, required=False
    )

    def get_filter_meta(self):
        """
        Get the filter metadata for the compress PDF serializer.

        Returns:
            A dictionary containing the compression levels and default level
        """

        return {
            "compression_levels": self.serialize_dj_choices(CompressLevels),
            "default_level": CompressLevels.medium,
        }
