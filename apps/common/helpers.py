import random
import secrets
import string

from django.conf import settings
from django.contrib.postgres.fields import ArrayField
from django.core.cache import cache
from django.core.cache.backends.base import DEFAULT_TIMEOUT
from rest_framework import serializers


def random_n_token(n=10):
    """Generate a random token with n length."""

    allowed_characters = string.ascii_letters + string.digits
    return "".join(secrets.choice(allowed_characters) for _ in range(n))


def unpack_dj_choices(choices):
    """Return value and corresponding label for that choice."""

    return [{"id": key, "identity": str(value)} for key, value in choices]


def unpack_single_dj_choice(djchoice, choice):
    """Return value and corresponding label for that choice."""

    return {
        "id": djchoice.get_choice(choice).value,
        "identity": djchoice.get_choice(choice).label,
    }


def validate_integer_length(length):
    """Validates the length of an integer."""

    def validator(value):
        """Validate the length of the integer."""

        value_str = str(value)
        if len(value_str) != length:
            raise serializers.ValidationError(f"Must be exactly {length} digits.")
        return value

    return validator


def random_n_digits(n=4):
    """Returns a random number with n length."""

    range_start = 10 ** (n - 1)
    range_end = (10**n) - 1
    return str(random.randint(range_start, range_end))


def generate_otp(identity, length=4, expiry=None):
    """
    Generate and cache an OTP for the given identity.

    Args:
        identity: The identity to generate OTP for (e.g., email, phone number)
        length: Number of digits in the OTP (default: 4)
        expiry: Cache expiry time in seconds (default: DEFAULT_TIMEOUT)

    Returns:
        The generated OTP as a string
    """

    key = f"otp_{identity}"
    cache.delete(key)
    otp = random_n_digits(length)
    cache.set(key=key, value=otp, timeout=expiry or DEFAULT_TIMEOUT)
    return otp


def validate_otp(identity, otp):
    """
    Validate an OTP for the given identity.

    Args:
        identity: The identity to validate OTP for (e.g., email, phone number)
        otp: The OTP to validate

    Returns:
        True if the OTP is valid, False otherwise
    """

    key = f"otp_{identity}"
    cached_otp = cache.get(key)
    if settings.MASTER_OTP_ENABLED and str(otp) == settings.MASTER_OTP:
        cache.delete(key)
        return True
    if cached_otp == str(otp):
        cache.delete(key)
        return True
    return False


class ChoiceDisplayField(serializers.Field):
    """Serializer field to represent choice field as {id: value, label: display}"""

    def to_representation(self, value):
        """Method to represent choice field as {id: value, label: display}"""

        if value in (None, "", []):
            return None if value in (None, "") else []
        model = self.parent.Meta.model
        model_field = model._meta.get_field(self.field_name)
        if isinstance(model_field, ArrayField):
            choices = dict(model_field.base_field.choices)
            return [{"id": item, "identity": choices.get(item, item)} for item in value]
        choices = dict(model_field.choices)
        return {"id": value, "identity": choices.get(value, value)}


def check_file_size(file):
    """Check if the file size is within the allowed limit."""

    size = settings.MAX_FILE_SIZE
    max_size = size * 1024 * 1024  # Convert MB to bytes
    if file.size > max_size:
        raise serializers.ValidationError(f"File size must be less than {size} MB.")
    return file


def generate_reset_token(user):
    """
    Generate a secure password reset token
    """

    cache_key = f"reset_token_{user.uuid}"
    cache.delete(cache_key)

    token = secrets.token_urlsafe(32)
    cache.set(cache_key, token, timeout=600)  # 10 minutes
    return token


def validate_reset_token(user, reset_token):
    """
    Validates the provided password reset token
    """

    cache_key = f"reset_token_{user.uuid}"
    cached_token = cache.get(cache_key)

    if not cached_token or cached_token != reset_token:
        return False
    cache.delete(cache_key)
    return True


def get_distinct_field_choices(model, field_name):
    """
    Build [{"label": ..., "value": ...}, ...] from the distinct, non-empty
    values currently present in `model` for `field_name`. Keeps dropdown
    filter meta in sync with real data instead of a hardcoded list that
    drifts as new values get added.

    Usage:
        get_distinct_field_choices(FileToolActivityLog, "tool_slug")
        get_distinct_field_choices(FileToolActivityLog, "file_format")
    """

    values = (
        model.objects.exclude(**{f"{field_name}__isnull": True})
        # .exclude(**{field_name: ""})
        .values_list(field_name, flat=True)
        .order_by(field_name)
        .distinct()
    )
    return [{"id": value, "identity": value} for value in values]
