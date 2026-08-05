from djchoices import ChoiceItem, DjangoChoices


class UserRole(DjangoChoices):
    """
    User role choices
    """

    SUPER_ADMIN = ChoiceItem("superadmin", "Super Admin")
    USER = ChoiceItem("user", "User")


class UserAuthProvider(DjangoChoices):
    """
    User authentication provider choices
    """

    EMAIL = ChoiceItem("email", "Email")
    GOOGLE = ChoiceItem("google", "Google")
