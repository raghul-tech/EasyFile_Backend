import secrets
import string


def random_n_token(n=10):
    """Geneerate a random token with `n` length."""

    allowed_characters = string.ascii_letters + string.digits
    return "".join(secrets.choice(allowed_characters) for _ in range(n))


def unpack_dj_choices(choices):
    """Return value and corresponding label for that choice."""

    return [{"id": key, "identity": str(value)} for key, value in choices]
