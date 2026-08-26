import random

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from django.utils.text import slugify

from apps.access.config import UserAuthProvider, UserRole
from apps.common.managers import BaseManager
from apps.common.models import (
    COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    COMMON_CHAR_FIELD_MAX_LENGTH,
    AbstractBaseCMModel,
)


class UserManager(BaseManager):

    def generate_username(self, email):
        """
        Generate a unique username based on email
        """

        username = slugify(email.split("@")[0])
        while self.filter(username=username).exists():
            username = f"{slugify(email.split('@')[0])}{random.randint(1000, 9999)}"
        return username

    def create_user(self, email, password=None, role=UserRole.user, **extra_fields):
        """
        Create and return a regular user with the given email and password.
        """

        if not email:
            raise ValueError("Email must be provided")
        email = self.normalize_email(email)
        username = self.generate_username(email)
        user = self.model(
            email=email, user_role=role, username=username, **extra_fields
        )
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save()
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """
        Create and return a superuser with the given email and password.
        """

        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("email_verified", True)
        extra_fields.setdefault("email_verified_at", timezone.now())
        user = self.create_user(email, password, role=UserRole.admin, **extra_fields)
        return user


class User(AbstractUser, AbstractBaseCMModel):
    """
    Custom user model that extends Django's AbstractUser.
    Uses email as the unique identifier instead of username.

    Fields:
    - email: Unique email address for user identification
    - password: Hashed password for authentication
    - username: Unique username for user identification
    - full_name: User's full name
    - phone_number: User's phone number
    - user_role: Role of the user (USER, ADMIN, etc.)
    - is_active: Whether the user account is active
    - is_deleted: Whether the user account is deleted
    - is_staff: Whether the user can access the admin site
    - is_superuser: Whether the user has all permissions
    - last_login: Last login timestamp
    - auth_provider: Authentication provider (email, google, etc.)
    - google_id: Google ID for Google authentication
    - email_verified: Whether the user's email has been verified
    - email_verified_at: When the user's email was verified
    """

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []
    objects = UserManager()

    email = models.EmailField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH, unique=True)
    password = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH)
    username = models.CharField(max_length=COMMON_CHAR_FIELD_MAX_LENGTH)
    full_name = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )
    phone_number = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )
    user_role = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=UserRole.choices,
        default=UserRole.user,
    )
    is_active = models.BooleanField(default=True)
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    last_login = models.DateTimeField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)
    auth_provider = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        choices=UserAuthProvider.choices,
        default=UserAuthProvider.email,
    )
    google_id = models.CharField(
        max_length=COMMON_CHAR_FIELD_MAX_LENGTH,
        **COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG,
    )
    email_verified = models.BooleanField(default=False)
    email_verified_at = models.DateTimeField(**COMMON_BLANK_AND_NULLABLE_FIELD_CONFIG)

    class Meta(AbstractBaseCMModel.Meta):
        default_related_name = "related_users"

    def __str__(self):
        return self.email

    def update_last_login(self):
        """update last login"""

        self.last_login = timezone.now()
        self.save(update_fields=["last_login"])

    def soft_delete(self):
        """Soft delete the user and free up the email"""

        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.is_active = False
        # Free up the email for new users
        self.email = f"{self.email}.deleted.{timezone.now().timestamp()}"
        self.save(update_fields=["is_deleted", "deleted_at", "is_active", "email"])
