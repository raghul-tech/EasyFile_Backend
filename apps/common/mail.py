from django.conf import settings
from django.core.files.storage import default_storage
from django.core.mail import get_connection
from django.core.mail.message import EmailMultiAlternatives


def app_send_mail(
    subject,
    message,
    recipient_list,
    from_email=None,
    fail_silently=False,
    auth_user=None,
    auth_password=None,
    host=None,
    connection=None,
    html_message=None,
    attachments: list[str] = None,
    **kwargs,
):
    """
    The replica of django.core.mail.send_mail(). The default django send_mail
    does not support cc and bcc options, so this is added here. Just a dry
    function that adds cc and bcc options.
    """

    if not settings.EMAIL_SEND_ENABLED:
        return None

    connection = connection or get_connection(
        username=auth_user,
        password=auth_password,
        host=host,
        fail_silently=fail_silently,
    )
    if from_email is None:
        from_email = settings.DEFAULT_FROM_EMAIL
    mail = EmailMultiAlternatives(
        subject,
        message,
        from_email,
        recipient_list,
        connection=connection,
        bcc=kwargs.get("bcc", None),
        cc=kwargs.get("cc", None),
        reply_to=kwargs.get("reply_to", None),
    )
    if html_message:
        mail.attach_alternative(html_message, "text/html")

    # attachments consists of list of string with represents the full media path
    if attachments:
        for attachment in attachments:
            if isinstance(attachment, tuple) and len(attachment) == 3:
                file_name, file_content, mimetype = attachment
                mail.attach(file_name, file_content, mimetype)
            else:
                if kwargs.get("is_default_storage"):
                    file_content = default_storage.open(attachment).read()
                else:
                    file_content = open(attachment, "rb").read()
                mail.attach(
                    attachment.split("/")[-1],
                    file_content,
                    "application/octet-stream",
                )
    try:
        return mail.send()
    except Exception as e:
        print(f"Error sending email: {e}")
        return str(e)
