# Create your views here.
from contextlib import suppress

from rest_framework import permissions, status
from rest_framework.exceptions import MethodNotAllowed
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

    def get_response_schema(self, response: Response, **kwargs):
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

    def partial_update(self, request, *args, **kwargs):
        with suppress(AttributeError):
            return self.get_app_response_schema(
                super().partial_update(request, *args, **kwargs)
            )
        raise MethodNotAllowed(method=self.get_request().method)
