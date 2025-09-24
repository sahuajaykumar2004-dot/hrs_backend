from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from django.core.mail import EmailMessage, EmailMultiAlternatives, send_mail
from django.conf import settings
from django.utils.crypto import get_random_string
from django.utils import timezone
from django.template.loader import render_to_string
from io import BytesIO
from xhtml2pdf import pisa
from .models import FranchiseInquiry
import os
import base64

User = get_user_model()


# Utility function for sending styled HTML email (with optional PDF attachment)
def send_html_mail(subject, message, html_message, recipient, attachment=None, attachment_name=None):
    """Send an email with text and HTML parts, optional PDF attachment."""
    from_email = f"{settings.SMTP_FROM_NAME} <{settings.DEFAULT_FROM_EMAIL}>"
    print(f"[EMAIL] Preparing email: subject='{subject}', to='{recipient}'")
    email = EmailMultiAlternatives(subject, message, from_email, [recipient])
    if html_message:
        email.attach_alternative(html_message, "text/html")
    if attachment and attachment_name:
        safe_name = os.path.basename(attachment_name)
        print(f"[EMAIL] Attaching PDF '{safe_name}' ({len(attachment)} bytes)")
        email.attach(safe_name, attachment, 'application/pdf')
    try:
        email.send(fail_silently=False)
        print("[EMAIL] Sent successfully")
    except Exception as send_err:
        print(f"[EMAIL ERROR] Failed to send: {send_err}")


# Utility function to render HTML template to PDF
def render_to_pdf(template_src, context_dict={}):
    """Render a Django template to PDF bytes using xhtml2pdf only."""
    print(f"[PDF] Starting generation from template '{template_src}'")
    html_string = render_to_string(template_src, context_dict)
    try:
        result = BytesIO()
        pisa_status = pisa.CreatePDF(src=html_string, dest=result)
        if pisa_status.err:
            print("[PDF ERROR] xhtml2pdf failed to generate PDF")
            return None
        pdf_bytes = result.getvalue()
        print(f"[PDF] Generated successfully ({len(pdf_bytes)} bytes)")
        return pdf_bytes
    except Exception as pisa_err:
        print(f"[PDF ERROR] xhtml2pdf exception: {pisa_err}")
        return None


# --- Handle user creation + welcome email ---
@receiver(post_save, sender=FranchiseInquiry)
def create_user_and_welcome(sender, instance, created, **kwargs):
    if created:
        raw_password = get_random_string(8)
        user, user_created = User.objects.get_or_create(
            email=instance.email,
            defaults={
                "phone": instance.mobile_no,
                "address": instance.address,
                "user_type": User.UserType.FRANCHISE_INQUIRY,
            },
        )
        if user_created:
            user.set_password(raw_password)
            user.save()

            message = (
                f"Hi {instance.name},\n\n"
                f"Your account has been created successfully.\n\n"
                f"Email: {user.email}\nPassword: {raw_password}\n\n"
                "Please log in and update your details.\n\n"
                "Thank you!"
            )
            html_message = f"""
            <html>
              <body style="font-family: Arial, sans-serif; color: #333;">
                <h2>Welcome to Our Platform, {instance.name}!</h2>
                <p>Your account has been created successfully.</p>
                <p><b>Email:</b> {user.email}<br>
                   <b>Password:</b> {raw_password}</p>
                <p>Please log in and update your details.</p>
                <p style="margin-top:20px;">Thank you,<br>Our Team</p>
              </body>
            </html>
            """
            send_html_mail("Welcome to Our Platform", message, html_message, user.email)


# --- Handle status changes (inquiry + franchise/documents) ---
@receiver(pre_save, sender=FranchiseInquiry)
def handle_status_changes(sender, instance, **kwargs):
    if not instance.pk:
        return  # only for updates

    old = FranchiseInquiry.objects.get(pk=instance.pk)

    # --- Inquiry review status changed ---
    if old.inquiry_status != instance.inquiry_status:
        instance.inquiry_reviewed_at = timezone.now()

        if instance.inquiry_status == "approved":
            upload_link = f"{settings.FRONTEND_URL}/upload_document.html?token={instance.upload_token}"
            expiry_info = instance.token_expires_at.strftime("%d %B %Y, %I:%M %p")

            message = (
                f"Hi {instance.name},\n\n"
                "Your inquiry has been approved.\n\n"
                f"Please upload your documents here (link valid until {expiry_info}):\n"
                f"{upload_link}\n\n"
                "Thank you!"
            )
            html_message = f"""
            <html>
              <body style="font-family: Arial, sans-serif; color: #333;">
                <h2>Good news, {instance.name}!</h2>
                <p>Your franchise inquiry has been <b style="color:green;">approved</b>.</p>
                <p>Please upload your documents using the secure link below:</p>
                <p>
                  <a href="{upload_link}" 
                     style="display:inline-block; padding:10px 15px; background:#007bff; color:white; text-decoration:none; border-radius:5px;">
                     Upload Documents
                  </a>
                </p>
                <p><b>Note:</b> This link will expire on <b>{expiry_info}</b>.</p>
                <p style="margin-top:20px;">Thank you,<br>Our Team</p>
              </body>
            </html>
            """
            send_html_mail("Franchise Inquiry Approved", message, html_message, instance.email)

        elif instance.inquiry_status == "denied":
            message = (
                f"Hi {instance.name},\n\n"
                "We regret to inform you that your inquiry has been denied.\n\n"
                "Thank you for your interest."
            )
            html_message = f"""
            <html>
              <body style="font-family: Arial, sans-serif; color: #333;">
                <h2>Hello {instance.name},</h2>
                <p>We regret to inform you that your franchise inquiry has been <b style="color:red;">denied</b>.</p>
                <p>Thank you for your interest in working with us.</p>
              </body>
            </html>
            """
            send_html_mail("Franchise Inquiry Denied", message, html_message, instance.email)

    # --- Franchise (document) review status changed ---
    if old.franchise_status != instance.franchise_status:
        instance.franchise_reviewed_at = timezone.now()

        if instance.franchise_status == "approved":
            city = instance.district.lower().replace(" ", "")
            country = instance.country.lower().replace(" ", "")
            company_email = f"{country}.{city}@pragathihrs.com"
            raw_password = f"{city}@phrs"

            instance.company_email = company_email

            # --- Prepare context for PDF ---
            logo_fs_path = os.path.join(settings.MEDIA_ROOT, 'profile_pictures', 'logo.png')
            logo_data_uri = None
            try:
                with open(logo_fs_path, 'rb') as logo_file:
                    encoded = base64.b64encode(logo_file.read()).decode('utf-8')
                    logo_data_uri = f"data:image/png;base64,{encoded}"
            except Exception:
                logo_data_uri = ""
            pdf_context = {
                "instance": instance,
                "company_email": company_email,
                "raw_password": raw_password,
                "approval_date": timezone.now(),
                "logo_url": logo_data_uri,
            }
            pdf_data = render_to_pdf("pdf/franchise_agreement.html", pdf_context)
            if pdf_data is None:
                print("[PDF] Generation returned None; email will be sent without attachment")

            # --- Email message ---
            message = (
                f"Hi {instance.name},\n\n"
                "Your submitted documents have been approved successfully.\n\n"
                f"This is your company email: {company_email}\n"
                f"This is your password: {raw_password}\n\n"
                "Please log in to your webmail through https://webmail.pragathihrs.com/\n\n"
                "Welcome aboard!"
            )
            html_message = f"""
            <html>
              <body style="font-family: Arial, sans-serif; color: #333;">
                <h2>Congratulations, {instance.name}!</h2>
                <p>Your franchise documents have been <b style=\"color:green;\">approved</b>.</p>
                <p>
                  <b>Company Email:</b> {company_email}<br/>
                  <b>Password:</b> {raw_password}
                </p>
                <p>Please log in to your webmail: <a href="https://webmail.pragathihrs.com/">https://webmail.pragathihrs.com/</a></p>
                <p>The approval certificate is attached as a PDF.</p>
                <p style="margin-top:20px;">Welcome aboard!<br/>Pragathi HRS Team</p>
              </body>
            </html>
            """

            # --- Send email with PDF ---
            print("[EMAIL] Sending approval email with PDF attachment if available")
            send_html_mail(
                "Franchise Documents Approved",
                message,
                html_message,
                instance.email,
                attachment=pdf_data,
                attachment_name="franchise_agreement.pdf"
            )

        elif instance.franchise_status == "denied":
            message = (
                f"Hi {instance.name},\n\n"
                "Unfortunately, your submitted documents have been denied.\n\n"
                "Please contact us for further clarification."
            )
            html_message = f"""
            <html>
              <body style="font-family: Arial, sans-serif; color: #333;">
                <h2>Hello {instance.name},</h2>
                <p>We’re sorry to inform you that your submitted documents were <b style="color:red;">denied</b>.</p>
                <p>Please contact our support team for further clarification.</p>
              </body>
            </html>
            """
            send_html_mail("Franchise Documents Denied", message, html_message, instance.email)
