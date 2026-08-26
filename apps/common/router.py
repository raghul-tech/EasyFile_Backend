from contextlib import suppress

from rest_framework.routers import SimpleRouter

from apps.common.helpers import random_n_token


class AppSimpleRouter(SimpleRouter):

    def get_default_basename(self, viewset):
        """
        Get the default basename for the viewset.
        """

        with suppress(AssertionError):
            return super().get_default_basename(viewset)
        return random_n_token()


router = AppSimpleRouter()
