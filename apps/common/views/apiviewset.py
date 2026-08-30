from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from rest_framework.decorators import action
from rest_framework.exceptions import MethodNotAllowed
from rest_framework.mixins import (
    CreateModelMixin,
    DestroyModelMixin,
    ListModelMixin,
    RetrieveModelMixin,
    UpdateModelMixin,
)
from rest_framework.viewsets import GenericViewSet

from apps.common.pagination import AppPagination
from apps.common.views import AppAPIView


class AppGenericViewSet(GenericViewSet):
    """
    Base viewset for all API viewsets.
    """

    lookup_field = "uuid"
    lookup_url_kwarg = "uuid"


class AppModelCUDAPIViewSet(
    AppAPIView, CreateModelMixin, UpdateModelMixin, DestroyModelMixin, AppGenericViewSet
):
    pass


class AppModelCreateAPIViewSet(AppAPIView, CreateModelMixin, AppGenericViewSet):
    pass


class AppModelRetrieveAPIViewSet(AppAPIView, RetrieveModelMixin, AppGenericViewSet):
    lookup_field = "uuid"
    lookup_url_kwarg = "uuid"


class AppModelUpdateAPIViewSet(AppAPIView, UpdateModelMixin, AppGenericViewSet):
    """
    Base viewset for update API viewsets.
    """

    def create(self, request, *args, **kwargs):
        """Not Supported."""

        raise MethodNotAllowed(request.method)

    def destroy(self, request, *args, **kwargs):
        """Not supported."""

        raise MethodNotAllowed(request.method)


class AppModelDestroyAPIViewSet(AppAPIView, DestroyModelMixin, AppGenericViewSet):
    pass


class AppModelListAPIViewSet(AppAPIView, ListModelMixin, AppGenericViewSet):

    pagination_class = AppPagination
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = []
    search_fields = []
    ordering_fields = "__all__"

    all_table_columns = {}

    @action(
        methods=["GET"],
        url_path="table-meta",
        detail=False,
    )
    def get_meta_for_table_handler(self, *args, **kwargs):

        return self.send_response(data=self.get_meta_for_table())

    def get_meta_for_table(self) -> dict:
        """
        Just an adaptor class for the `get_meta_for_table_handler`.
        Overridden on the child classes to send data.
        """

        return {
            "columns": self.get_table_columns(),
            "filter_data": (
                self.serializer_class(
                    context=self.get_serializer_context()
                ).get_filter_meta()
                if self.serializer_class
                else {}
            ),
            # "sort_by": self.get_sorting_options(),
        }

    def get_table_columns(self) -> dict:
        """
        Returns all the columns for the table in order. Got from the
        preference of the user. Overridden in child.
        """

        return self.all_table_columns
