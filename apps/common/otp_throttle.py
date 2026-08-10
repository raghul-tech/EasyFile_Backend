from django.core.cache import cache
from django.utils import timezone

COOLDOWN_SECONDS = 30
MAX_ATTEMPTS = 5
WINDOW_SECONDS = 3600


def check_and_apply_otp_throttle(
    identifier: str,
    purpose: str,
    cooldown_seconds: int = COOLDOWN_SECONDS,
    max_attempts: int = MAX_ATTEMPTS,
    window_seconds: int = WINDOW_SECONDS,
):
    """Check and apply OTP send throttling"""

    cooldown_key = f"otp_cooldown:{purpose}:{identifier}"
    count_key = f"otp_count:{purpose}:{identifier}"
    current_count = cache.get(count_key, 0)
    if current_count >= max_attempts:
        raise Exception("Too many OTP requests. Please try again later.")
    if cooldown_expiry := cache.get(cooldown_key):
        remaining_time = max(0, int((cooldown_expiry - timezone.now()).total_seconds()))
        raise Exception(
            f"Please wait {remaining_time} seconds before requesting another OTP."
        )
    expiry_time = timezone.now() + timezone.timedelta(seconds=cooldown_seconds)
    cache.set(cooldown_key, expiry_time, timeout=cooldown_seconds)
    if current_count == 0:
        cache.set(count_key, 1, timeout=window_seconds)
    else:
        cache.incr(count_key)
