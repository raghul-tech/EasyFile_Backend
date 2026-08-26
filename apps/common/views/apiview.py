from rest_framework.exceptions import NotFound
from rest_framework.views import APIView

from apps.common.mixins import AuthAPIViewMixin


class AppAPIView(AuthAPIViewMixin, APIView):

    get_object_model = None
    serializer_class = None

    def get_valid_serializer(self, instance=None):

        assert self.serializer_class
        serializer = self.serializer_class(
            data=self.request.data,
            context=self.get_serializer_context(),
            instance=instance,
        )
        serializer.is_valid(raise_exception=True)
        return serializer

    def get_serializer_context(self):
        return {"request": self.get_request()}

    def get_object(self, exception=NotFound, identifier="pk"):

        if self.get_object_model:
            _object = self.get_object_model.objects.get_or_none(
                **{identifier: self.kwargs[identifier]}
            )
            if not _object:
                raise exception
            return _object
        return super().get_object()
