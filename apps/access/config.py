from djchoices import ChoiceItem, DjangoChoices


class UserRole(DjangoChoices):
    """
    User role choices
    """

    admin = ChoiceItem("admin", "Admin")
    user = ChoiceItem("user", "User")


class UserAuthProvider(DjangoChoices):
    """
    User authentication provider choices
    """

    email = ChoiceItem("email", "Email")
    google = ChoiceItem("google", "Google")
