from rest_framework import serializers

from apps.common.helpers import check_file_size
from apps.common.serializers import AppSerializer
from apps.filetools.config import CompressLevels, CompressLevelsQuality


class CompressImageSerializer(AppSerializer):

    file = serializers.FileField(validators=[check_file_size])
    compression_level = serializers.ChoiceField(
        choices=CompressLevels.choices, default=CompressLevels.medium, required=False
    )
    quality = serializers.IntegerField(required=False, min_value=1, max_value=95)

    def get_filter_meta(self):
        """
        Returns the filter metadata.
        """

        return {
            "compression_levels": self.serialize_dj_choices(CompressLevels.choices),
            "compression_levels_quality": self.serialize_dj_choices(
                CompressLevelsQuality.choices
            ),
            "quality_range": {"min": 1, "max": 95},
            "default_level": CompressLevels.medium,
        }
