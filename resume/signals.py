from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.crypto import get_random_string

from .models import ResumeSubmission

User = get_user_model()


@receiver(post_save, sender=ResumeSubmission)
def create_user_and_send_mail(sender, instance, created, **kwargs):
    if created:
        # 1️⃣ Create a user account if not exists
        user, user_created = User.objects.get_or_create(
            email=instance.email,
            defaults={
                "is_active": True,
                "user_type": User.UserType.SUBMIT_RESUME,  # optional
            }
        )
        if user_created:
            # Set a default random password
            password = get_random_string(8)
            user.set_password(password)
            user.save()

            # Send credentials email to user
            context = {
                "full_name": instance.full_name,
                "user_email": instance.email,
                "user_password": password,
            }
            subject = "Your Account Credentials"
            from_email = f"{settings.SMTP_FROM_NAME} <{settings.DEFAULT_FROM_EMAIL}>"
            to = [instance.email]

            html_content = render_to_string(
                "emails/resume_submission_user.html", context)
            text_content = (
                f"Hello {instance.full_name},\n\n"
                f"Your account has been created successfully. Here are your login credentials:\n"
                f"Email: {instance.email}\n"
                f"Password: {password}\n\n"
                f"Please change your password after your first login.\n\n"
                f"Regards,\n{settings.SMTP_FROM_NAME}"
            )

            msg = EmailMultiAlternatives(subject, text_content, from_email, to)
            msg.attach_alternative(html_content, "text/html")
            msg.send()

        # 3️⃣ Notify Admin (optional)
        if hasattr(settings, "ADMIN_EMAIL") and settings.ADMIN_EMAIL:
            admin_context = {
                "full_name": instance.full_name,
                "email": instance.email,
                "phone": instance.phone,
                "job_position": instance.job_position,
            }
            admin_subject = f"New Resume Submission: {instance.full_name}"
            admin_to = [settings.ADMIN_EMAIL]

            admin_html = render_to_string(
                "emails/resume_submission_admin.html", admin_context)
            admin_text = (
                f"New resume submitted by {instance.full_name} ({instance.email}).\n"
                f"Phone: {instance.phone}\n"
                f"Position: {instance.job_position}"
            )

            admin_msg = EmailMultiAlternatives(
                admin_subject, admin_text, from_email, admin_to)
            admin_msg.attach_alternative(admin_html, "text/html")
            admin_msg.send()
