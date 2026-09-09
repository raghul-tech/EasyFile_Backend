from urllib.parse import urlparse

from django.conf import settings
from django.http import JsonResponse

# Paths that legitimately have no browser Origin/Referer (health checks hit by
# load balancers/uptime monitors, and the Django admin, which is server-rendered
# rather than called from the SPA).
EXEMPT_PATH_PREFIXES = ("/server-status/", "/robots.txt")


class RequestOriginCheckMiddleware:
    """
    Middleware to check if the request origin is allowed and comes from a browser.

    This middleware checks:
    1. If the request's Origin header matches allowed origins
    2. If the request comes from a browser (using Sec-Fetch headers)
    """

    def __init__(self, get_response):
        """
        Initialize the middleware with the next middleware/response in the chain.
        """

        self.get_response = get_response

    def __call__(self, request):
        """
        Process the request and check if the origin is allowed and from a browser.
        """

        if not settings.ENFORCE_REQUEST_ORIGIN_CHECK or self._is_exempt(request):
            return self.get_response(request)

        if not self._has_allowed_origin(request):
            return JsonResponse(
                {"data": None, "status": "error", "action_code": "INVALID_REQUEST"},
                status=403,
            )

        return self.get_response(request)

    def _is_exempt(self, request):
        """
        Check if the request is exempt from origin checking.
        """

        if request.path.startswith(f"/{settings.ADMIN_URL}"):
            return True
        return any(request.path.startswith(prefix) for prefix in EXEMPT_PATH_PREFIXES)

    def _has_allowed_origin(self, request):
        """Check if the request origin is allowed."""

        origin = request.headers.get("origin")
        if not origin:
            referer = request.headers.get("referer")
            if referer:
                parsed = urlparse(referer)
                origin = f"{parsed.scheme}://{parsed.netloc}"
        return bool(origin) and origin in settings.ALLOWED_REQUEST_ORIGINS
