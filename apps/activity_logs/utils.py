import os
import uuid

import requests

ANONYMOUS_ID_COOKIE = "easyfile_anon_id"
ANONYMOUS_ID_COOKIE_MAX_AGE = 60 * 60 * 24 * 365  # 1 year


def get_client_ip(request):
    """
    Best-effort client IP resolution, respecting a reverse proxy's
    X-Forwarded-For header when present.
    """

    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def get_location_from_ip(ip_address):
    """
    Resolve a rough location string ("City, Country") from an IP via
    ip-api.com's free endpoint. Never raises — returns None on any
    failure (network error, rate limit, invalid IP, etc).
    """

    empty = {"location": None, "location_metadata": None}
    if not ip_address or ip_address in ("127.0.0.1", "::1"):
        return empty

    try:
        response = requests.get(
            f"http://ip-api.com/json/{ip_address}",
            timeout=3,
        )
        response.raise_for_status()
        data = response.json()

        if data.get("status") != "success":
            return empty
        city = data.get("city")
        region_name = data.get("regionName")
        country = data.get("country")

        return {
            "location": ", ".join(
                filter(
                    None,
                    [city, region_name, country],
                )
            )
            or None,
            "location_metadata": data,
        }

    except Exception:
        return empty


def get_anonymous_id(request):
    """
    Read an existing anonymous id from header/cookie,
    or fallback to the most recent anonymous_id from the same IP address.
    """

    anon_id = request.headers.get("X-Anonymous-Id") or request.headers.get(
        "X-Client-Id"
    )
    if anon_id and anon_id.strip():
        return anon_id.strip()

    anon_id = request.COOKIES.get(ANONYMOUS_ID_COOKIE)
    if anon_id and anon_id.strip():
        return anon_id.strip()

    ip_address = get_client_ip(request)
    if ip_address:
        try:
            from apps.activity_logs.models import FileToolActivityLog

            existing_log = (
                FileToolActivityLog.objects.filter(
                    ip_address=ip_address,
                    user__isnull=True,
                )
                .exclude(anonymous_id__isnull=True)
                .exclude(anonymous_id="")
                .order_by("-created")
                .values_list("anonymous_id", flat=True)
                .first()
            )
            if existing_log:
                return existing_log
        except Exception:
            pass

    return None


def get_or_create_anonymous_id(request):
    """
    Returns (anonymous_id, is_new). If is_new, the caller should set it
    as a cookie on the response so the client keeps sending it back.
    """

    existing = get_anonymous_id(request)
    if existing:
        return existing, False
    return str(uuid.uuid4()), True


def get_file_metadata(file_obj):
    """
    Extract (file_name, file_size, file_format) from a Django
    UploadedFile-like object. Returns an empty dict if no file.
    """

    if not file_obj:
        return {}

    name, ext = os.path.splitext(getattr(file_obj, "name", "") or "")
    return {
        "file_name": name,
        "file_size": getattr(file_obj, "size", None),
        "file_format": ext.lstrip(".").lower() or None,
    }


def extract_error_message(response):
    """
    Pull a human-readable error string out of a DRF Response.
    Returns None for successful / non-DRF responses (e.g. FileResponse).
    """

    data = getattr(response, "data", None)
    if not data:
        return None
    if isinstance(data, dict):
        if "error" in data:
            msg = data["error"]
            detail = data.get("detail")
            return f"{msg}: {detail}" if detail else str(msg)
        if "detail" in data:
            return str(data["detail"])
        return str(data)
    return str(data)
