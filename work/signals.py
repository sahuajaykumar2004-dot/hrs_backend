# work/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.crypto import get_random_string

from .models import WorkInquiry

User = get_user_model()


@receiver(post_save, sender=WorkInquiry)
def create_user_and_send_mail(sender, instance, created, **kwargs):
    if created:
        # 1️⃣ Create a user account if not exists
        user, user_created = User.objects.get_or_create(
            email=instance.email,
            defaults={
                "is_active": True,
                "user_type": User.UserType.WORK_INQUIRY,  # depends on your user model
            }
        )
        # generate a password if user is newly created
        password = None
        if user_created:
            password = get_random_string(10)  # random 10-char password
            user.set_password(password)
            user.save()

        # 2️⃣ Send HTML email with account credentials
        context = {
            "name": instance.name,
            "company_name": instance.company_name,
            "service": instance.get_service_display(),
            "email": instance.email,
            "password": password,  # will be None if user already existed
        }
        subject = "Work Inquiry Received & Account Created"
        from_email = f"{settings.SMTP_FROM_NAME} <{settings.DEFAULT_FROM_EMAIL}>"
        to = [instance.email]

        html_content = render_to_string(
            "emails/work_inquiry_user.html", context)
        text_content = (
            f"Hello {instance.name},\n\n"
            f"Thank you for your inquiry regarding {instance.get_service_display()}.\n"
        )
        if password:  # only if account created
            text_content += (
                f"\nWe have created an account for you.\n"
                f"Login Email: {instance.email}\n"
                f"Password: {password}\n\n"
                f"Please log in and change your password after first login.\n"
            )
        else:
            text_content += (
                "\nYou already have an account with us. "
                "Please log in using your existing credentials.\n"
            )

        text_content += f"\nRegards,\n{settings.SMTP_FROM_NAME}"

        msg = EmailMultiAlternatives(subject, text_content, from_email, to)
        msg.attach_alternative(html_content, "text/html")
        msg.send()

        # 3️⃣ Notify Admin
        if hasattr(settings, "ADMIN_EMAIL") and settings.ADMIN_EMAIL:
            admin_context = {
                "name": instance.name,
                "email": instance.email,
                "mobile": instance.mobile,
                "company_name": instance.company_name,
                "designation": instance.designation,
                "service": instance.get_service_display(),
                "country": instance.country,
                "state": instance.state,
                "district": instance.district,
                "address": instance.address,
                "message": instance.message,
            }
            admin_subject = f"New Work Inquiry from {instance.name}"
            admin_to = [settings.ADMIN_EMAIL]

            admin_html = render_to_string(
                "emails/work_inquiry_admin.html", admin_context)
            admin_text = (
                f"New work inquiry received.\n\n"
                f"Name: {instance.name}\n"
                f"Email: {instance.email}\n"
                f"Mobile: {instance.mobile}\n"
                f"Company: {instance.company_name}\n"
                f"Designation: {instance.designation}\n"
                f"Service: {instance.get_service_display()}\n"
                f"Location: {instance.district}, {instance.state}, {instance.country}\n"
                f"Address: {instance.address}\n"
                f"Message: {instance.message or 'N/A'}"
            )

            admin_msg = EmailMultiAlternatives(
                admin_subject, admin_text, from_email, admin_to)
            admin_msg.attach_alternative(admin_html, "text/html")
            admin_msg.send()
