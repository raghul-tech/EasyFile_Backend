import base64

from celery import shared_task

from apps.common.mail import app_send_mail


@shared_task
def trigger_email(
    subject,
    recipients,
    html_message,
    sender_email=None,
    attachments=None,
    message=None,
    **kwargs,
):
    """Task to send email in the background."""

    if not isinstance(recipients, list):
        recipients = [recipients]

    # Prepare email context
    email_context = {
        "subject": subject,
        "message": message or "",
        "recipient_list": recipients,
        "html_message": html_message,
        "from_email": sender_email,
        "fail_silently": False,
        "reply_to": [],
        **kwargs,
    }

    # Add attachments if provided
    if attachments:
        email_context["attachments"] = []
        for attachment in attachments:
            if isinstance(attachment, dict):
                # If the attachment is a dict, decode base64 content and add necessary details
                filename = attachment.get("Name")
                content = base64.b64decode(attachment.get("Content"))
                content_type = attachment.get("ContentType")

                # Add the attachment to the email context
                email_context["attachments"].append((filename, content, content_type))
            else:
                # If the attachment is not a dict (i.e., file path or bytes), attach it directly
                email_context["attachments"].append(attachment)

    # Call your custom app_send_mail to send the email
    data = app_send_mail(**email_context)
    return {"success": "Email Send successfully.", "data": data}
