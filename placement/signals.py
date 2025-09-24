# placement/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.utils.crypto import get_random_string
from django.template.loader import render_to_string

from .models import PlacementInquiry

User = get_user_model()


@receiver(post_save, sender=PlacementInquiry)
def create_user_and_send_mails(sender, instance, created, **kwargs):
    if not created:
        return

    email = instance.email
    name = instance.candidate_name

    # 1. Create user if not exists
    user, user_created = User.objects.get_or_create(
        email=email,
        defaults={
            "is_active": True,
            "user_type": User.UserType.PLACEMENT_INQUIRY,
        }
    )

    raw_password = None
    if user_created:
        raw_password = get_random_string(8)  # random password
        user.set_password(raw_password)
        user.save()

    # 2. Send credentials mail to user
    if raw_password:  # only if user was created
        subject = "Your Account Credentials"
        from_email = f"{settings.SMTP_FROM_NAME} <{settings.DEFAULT_FROM_EMAIL}>"
        to = [email]

        context = {
            "name": name,
            "email": email,
            "password": raw_password,
        }

        text_content = (
            f"Hello {name},\n\n"
            f"Your account has been created successfully.\n"
            f"Email: {email}\n"
            f"Password: {raw_password}\n\n"
            f"Please login and change your password after first login.\n"
        )

        html_content = render_to_string(
            "emails/placement_user_credentials.html", context)

        msg = EmailMultiAlternatives(subject, text_content, from_email, to)
        msg.attach_alternative(html_content, "text/html")
        msg.send()

    # 3. Send admin notification mail
    if hasattr(settings, "ADMIN_EMAIL") and settings.ADMIN_EMAIL:
        subject = f"New Placement Inquiry: {name}"
        from_email = f"{settings.SMTP_FROM_NAME} <{settings.DEFAULT_FROM_EMAIL}>"
        to = [settings.ADMIN_EMAIL]

        context = {
            "name": instance.candidate_name,
            "mobile": instance.mobile,
            "email": instance.email,
            "job_title": instance.job_title,
            "experience": instance.experience,
            "education": instance.education,
            "last_company": instance.last_company,
            "last_role": instance.last_role,
            "current_city": instance.current_city,
            "preferred_city": instance.preferred_city,
            "current_ctc": instance.current_ctc,
            "expected_ctc": instance.expected_ctc,
            "notice_period": instance.notice_period,
            "work_details": instance.work_details,
        }

        text_content = (
            f"New placement inquiry from {instance.candidate_name} ({instance.email}).\n"
            f"Job Title: {instance.job_title}\nExperience: {instance.experience} years\n"
            f"Mobile: {instance.mobile}\nEducation: {instance.education}\n"
        )

        html_content = render_to_string(
            "emails/placement_admin_notification.html", context)

        msg = EmailMultiAlternatives(subject, text_content, from_email, to)
        msg.attach_alternative(html_content, "text/html")
        msg.send()
