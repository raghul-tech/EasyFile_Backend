from djchoices import ChoiceItem, DjangoChoices


class ActivityStatus(DjangoChoices):
    success = ChoiceItem("success", "Success")
    failed = ChoiceItem("failed", "Failed")
