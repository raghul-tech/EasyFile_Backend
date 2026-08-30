from urllib.parse import urlparse

from django.conf import settings
from django.http import JsonResponse

# Paths that legitimately have no browser Origin/Referer (health checks hit by
# load balancers/uptime monitors, and the Django admin, which is server-rendered
# rather than called from the SPA).
EXEMPT_PATH_PREFIXES = ("/server-status/",)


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

        if not self._is_from_browser(request):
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

    def _is_from_browser(self, request):
        """
        Check if the request comes from a browser using Sec-Fetch headers.

        Modern browsers automatically send Sec-Fetch-* headers that are
        difficult to replicate correctly in scripts/tools like curl or Postman.
        """

        # Check for browser-specific Sec-Fetch headers
        sec_fetch_site = request.headers.get("sec-fetch-site")
        sec_fetch_mode = request.headers.get("sec-fetch-mode")
        sec_fetch_dest = request.headers.get("sec-fetch-dest")

        # If none of these headers are present, it's likely not a browser
        if not sec_fetch_site and not sec_fetch_mode and not sec_fetch_dest:
            return False

        # Validate Sec-Fetch-Site (should be same-origin, same-site, or none)
        if sec_fetch_site and sec_fetch_site not in [
            "same-origin",
            "same-site",
            "none",
        ]:
            return False

        # Validate Sec-Fetch-Mode (should be cors, navigate, or same-origin)
        if sec_fetch_mode and sec_fetch_mode not in ["cors", "navigate", "same-origin"]:
            return False

        # Validate Sec-Fetch-Dest (should be empty or valid value)
        valid_dest_values = [
            "",
            "document",
            "empty",
            "iframe",
            "image",
            "script",
            "style",
        ]
        if sec_fetch_dest and sec_fetch_dest not in valid_dest_values:
            return False

        return True
