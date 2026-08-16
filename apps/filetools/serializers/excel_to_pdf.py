from rest_framework import serializers

from apps.common.serializers import AppSerializer


class ExcelToPdfSerializer(AppSerializer):
    """
    Serializer for converting Excel files to PDF.
    """

    file = serializers.FileField()

    def validate(self, attrs):
        """
        Validate the file is an Excel file.
        """

        file = attrs.get("file")
        if not file.name.endswith((".xlsx", ".xls")):
            raise serializers.ValidationError({"error": "File must be an Excel file"})
        return attrs
