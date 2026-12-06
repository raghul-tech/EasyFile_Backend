import logging

from rest_framework.status import is_success

from apps.activity_logs.config import ActivityStatus
from apps.activity_logs.models import FileToolActivityLog
from apps.activity_logs.utils import (
    ANONYMOUS_ID_COOKIE,
    ANONYMOUS_ID_COOKIE_MAX_AGE,
    extract_error_message,
    get_client_ip,
    get_file_metadata,
    get_location_from_ip,
    get_or_create_anonymous_id,
)

logger = logging.getLogger(__name__)


class FileToolActivityLogMixin:
    """
    Drop-in mixin for file-tool API views that automatically logs every
    request (success or failure) to FileToolsActivityLogs.

    Usage:
        class ConvertImageAPIView(FileToolActivityLogMixin, NonAuthAPIViewMixin, AppAPIView):
            tool_slug = "convert-image"
            log_file_field = "file"   # key inside serializer.validated_data
            ...

    If a view doesn't use a serializer field for the file (or logs a
    file it built internally), call `self.set_activity_log_file(file_obj)`
    at the point it becomes available, and the mixin will pick it up.
    """

    tool_slug = None
    log_file_field = "file"
    activity_log_model = FileToolActivityLog

    def get_tool_slug(self):
        """
        Get the tool slug for logging.
        """

        if not self.tool_slug:
            raise NotImplementedError(
                f"{self.__class__.__name__} must set `tool_slug`."
            )
        return self.tool_slug

    def set_activity_log_file(self, file_obj):
        """Call explicitly if the file isn't reachable via serializer/request.FILES."""

        self._activity_log_file = file_obj

    def get_log_file(self):
        """
        Get the file object for logging.
        """

        file_obj = getattr(self, "_activity_log_file", None)
        if file_obj:
            return file_obj
        serializer = getattr(self, "_activity_log_serializer", None)
        if serializer is not None:
            file_obj = serializer.validated_data.get(self.log_file_field)
            if file_obj:
                return file_obj
        return self.request.FILES.get(self.log_file_field)

    def set_file_metadata(self, name, size, ext):
        """
        Create a file metadata dictionary from individual components.
        """
        self._activity_log_file_metadata = {
            "file_size": size,
            "file_format": ext,
            "file_name": name,
        }

    def get_valid_serializer(self, *args, **kwargs):
        """
        Capture the validated serializer for logging.
        """

        serializer = super().get_valid_serializer(*args, **kwargs)
        self._activity_log_serializer = serializer
        self._activity_log_should_log = True
        return serializer

    def finalize_response(self, request, response, *args, **kwargs):
        """
        Write the activity log after the response is generated.
        """

        response = super().finalize_response(request, response, *args, **kwargs)
        if getattr(self, "_activity_log_should_log", False):
            try:
                self._write_activity_log(request, response)
            except Exception:
                logger.exception(
                    "Failed to write activity log for tool=%s", self.tool_slug
                )
        return response

    def _write_activity_log(self, request, response):
        """
        Write the activity log to the database.
        """

        status_code = response.status_code
        status = (
            ActivityStatus.success if is_success(status_code) else ActivityStatus.failed
        )
        ip_address = get_client_ip(request)

        if request.user.is_authenticated:
            user = request.user
            anonymous_id = None
            is_new_anon_id = False
        else:
            user = None
            anonymous_id, is_new_anon_id = get_or_create_anonymous_id(request)

        file_meta = (
            self._activity_log_file_metadata
            if getattr(self, "_activity_log_file_metadata", None)
            else get_file_metadata(self.get_log_file())
        )
        error_message = (
            extract_error_message(response) if not is_success(status_code) else None
        )
        location = get_location_from_ip(ip_address)

        self.activity_log_model.objects.create(
            user=user,
            anonymous_id=anonymous_id,
            ip_address=ip_address,
            tool_slug=self.get_tool_slug(),
            status_code=status_code,
            status=status,
            error_message=error_message,
            **location,
            **file_meta,
        )

        if not request.user.is_authenticated and anonymous_id:
            response["X-Anonymous-Id"] = anonymous_id
            if (
                is_new_anon_id
                or request.COOKIES.get(ANONYMOUS_ID_COOKIE) != anonymous_id
            ):
                response.set_cookie(
                    ANONYMOUS_ID_COOKIE,
                    anonymous_id,
                    max_age=ANONYMOUS_ID_COOKIE_MAX_AGE,
                    httponly=False,
                    samesite="Lax",
                )
