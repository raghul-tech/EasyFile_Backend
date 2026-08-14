from rest_framework import serializers

from apps.common.serializers import AppSerializer
from apps.filetools.config import (
    CompressLevels,
    CompressLevelsQuality,
    ImageFormats,
    ResizeUnits,
)


class ConvertImageSerializer(AppSerializer):

    file = serializers.FileField()
    target_ext = serializers.ChoiceField(choices=ImageFormats.choices)

    def validate_target_ext(self, value):
        """
        Validate and normalize the target extension.
        """

        return value.lower().strip(".")

    def get_filter_meta(self):
        """Returns the filter metadata."""

        return {
            "target_ext": self.serialize_dj_choices(ImageFormats.choices),
        }


class ResizeImageSerializer(AppSerializer):

    file = serializers.FileField()
    unit = serializers.ChoiceField(choices=ResizeUnits.choices, default=ResizeUnits.px)
    width = serializers.FloatField(required=False, min_value=0.01)
    height = serializers.FloatField(required=False, min_value=0.01)
    maintain_aspect_ratio = serializers.BooleanField(default=True)

    def validate(self, attrs):
        """
        Validate the resize parameters.
        """

        width = attrs.get("width")
        height = attrs.get("height")

        if width is None and height is None:
            raise serializers.ValidationError("Provide at least one of width or height")

        if attrs["unit"] == ResizeUnits.px:
            for key in ("width", "height"):
                val = attrs.get(key)
                if val is not None and val != int(val):
                    raise serializers.ValidationError(
                        {key: "Pixel values must be whole numbers"}
                    )
            if attrs.get("width"):
                attrs["width"] = int(attrs["width"])
            if attrs.get("height"):
                attrs["height"] = int(attrs["height"])
        else:  # percent
            for key in ("width", "height"):
                val = attrs.get(key)
                if val is not None and val > 1000:
                    raise serializers.ValidationError({key: "Percentage too large"})

        return attrs

    def get_filter_meta(self):
        """
        Returns the filter metadata.
        """

        return {
            "units": self.serialize_dj_choices(ResizeUnits.choices),
        }


class CompressImageSerializer(AppSerializer):

    file = serializers.FileField()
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
