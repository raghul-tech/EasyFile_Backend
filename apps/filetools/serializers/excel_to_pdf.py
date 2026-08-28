from rest_framework import serializers

from apps.common.celery_health import is_celery_available
from apps.common.helpers import check_file_size
from apps.common.serializers import AppSerializer


class ExcelToPdfSerializer(AppSerializer):
    """
    Serializer for converting Excel files to PDF.
    """

    file = serializers.FileField(validators=[check_file_size])

    def validate(self, attrs):
        """
        Validate the file is an Excel file.
        """

        if not is_celery_available():
            raise serializers.ValidationError(
                "Excel to PDF conversion is temporarily "
                "unavailable. Please try again later."
            )
        file = attrs.get("file")
        if not file.name.endswith((".xlsx")):
            raise serializers.ValidationError(
                {"error": "File must be an Excel file (.xlsx)"}
            )
        return attrs
