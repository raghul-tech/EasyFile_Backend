# Create your views here.
import io
import os
from contextlib import suppress

import filetype
from django.http import FileResponse
from rest_framework import permissions, status
from rest_framework.exceptions import MethodNotAllowed, ValidationError
from rest_framework.response import Response
from rest_framework.status import is_success


class NonAuthAPIViewMixin:
    """
    Mixin to allow any user to access the view
    """

    permission_classes = [permissions.AllowAny]


class AuthAPIViewMixin:
    """
    Mixin to allow only authenticated users to access the view
    """

    def get_request(self):
        return self.request

    def get_user(self):
        return self.get_request().user

    @staticmethod
    def send_file_response(
        file_stream,
        filename,
        content_type="application/octet-stream",
        extra_headers=None,
    ):
        """
        Standard way to return a downloadable file from any view.
        file_stream: a file-like object (io.BytesIO, or anything with .read()) or raw bytes
        filename: the name the browser will save the file as
        content_type: MIME type — pass the correct one per file type (see note below)
        extra_headers: optional dict of additional headers to set
        """

        if isinstance(file_stream, (bytes, bytearray)):
            file_stream = io.BytesIO(file_stream)

        response = FileResponse(
            file_stream,
            as_attachment=True,
            filename=filename,
            content_type=content_type,
        )
        if extra_headers:
            for key, value in extra_headers.items():
                response[key] = value
        return response

    def get_file_type(self, file_stream):
        """
        Detect the file type from the file stream
        """

        kind = filetype.guess(file_stream)
        if kind is None:
            return None
        return kind.extension.lower()

    def get_file_name(self, uploaded_file):
        """Get the file name without extension"""

        name_without_ext, _ = os.path.splitext(uploaded_file.name)
        return name_without_ext

    @staticmethod
    def send_response(
        data=None, status_code=status.HTTP_200_OK, action_code="DO_NOTHING", **kwargs
    ):
        return Response(
            data={
                "data": data,
                "status": "success" if is_success(status_code) else "error",
                "action_code": action_code,
                **kwargs,
            },
            status=status_code,
        )

    def send_error_response(
        self, data, status_code=status.HTTP_400_BAD_REQUEST, **kwargs
    ):
        return self.send_response(data, status_code, **kwargs)

    def get_app_response_schema(self, response: Response, **kwargs):
        return self.send_response(
            data=response.data, status_code=response.status_code, **kwargs
        )

    def list(self, request, *args, **kwargs):
        with suppress(AttributeError):
            return self.get_app_response_schema(super().list(request, *args, **kwargs))
        raise MethodNotAllowed(method=self.get_request().method)

    def retrieve(self, request, *args, **kwargs):
        with suppress(AttributeError):
            return self.get_app_response_schema(
                super().retrieve(request, *args, **kwargs)
            )
        raise MethodNotAllowed(method=self.get_request().method)

    def create(self, request, *args, **kwargs):
        with suppress(AttributeError):
            return self.get_app_response_schema(
                super().create(request, *args, **kwargs)
            )
        raise MethodNotAllowed(method=self.get_request().method)

    def update(self, request, *args, **kwargs):
        with suppress(AttributeError):
            return self.get_app_response_schema(
                super().update(request, *args, **kwargs)
            )
        raise MethodNotAllowed(method=self.get_request().method)

    def destroy(self, request, *args, **kwargs):
        with suppress(AttributeError):
            return self.get_app_response_schema(
                super().destroy(request, *args, **kwargs)
            )
        raise MethodNotAllowed(method=self.get_request().method)

    # def partial_update(self, request, *args, **kwargs):
    #     with suppress(AttributeError):
    #         return self.get_app_response_schema(
    #             super().partial_update(request, *args, **kwargs)
    #         )
    #     raise MethodNotAllowed(method=self.get_request().method)


class SortingMixin(AuthAPIViewMixin):
    """
    A mixin class for adding sorting functionality to API views.
    """

    def get_queryset(self):
        """Overridden to sort the queryset based on the query parameters passed."""

        return self.get_sorted_queryset(super().get_queryset())

    def get_sorted_queryset(self, queryset):
        """
        Return a sorted queryset based on the 'sort_by' query parameter.
        """

        if sort_by := self.request.query_params.getlist("sort_by"):
            try:
                queryset = queryset.order_by(*sort_by)
            except Exception:
                raise ValidationError("Invalid field name for sorting.")
        return queryset

    def get_default_sorting_options(self):
        """
        Return the default sorting options as a dictionary of option IDs and labels.
        """

        return {
            "-created": "Created (Newest First)",
            "created": "Created (Oldest First)",
        }

    def get_sorting_meta(self, sorting_options: dict):
        """Return value and corresponding label for sorting the list."""

        return [
            {"id": key, "identity": value} for key, value in sorting_options.items()
        ]

    def get_sorting_options(self, specific_options={}):
        """
        Return the sorting options with specific additional options as a dictionary of option IDs and labels.
        """

        options = self.get_default_sorting_options().copy()
        options.update(specific_options)
        return self.get_sorting_meta(options)
