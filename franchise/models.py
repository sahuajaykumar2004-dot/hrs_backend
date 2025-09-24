from django.db import models
import uuid
import os
from django.utils import timezone
from datetime import timedelta


class FranchiseInquiry(models.Model):
    # User details
    name = models.CharField(max_length=150)
    email = models.EmailField()
    mobile_no = models.CharField(max_length=15)
    country = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    address = models.TextField()
    message = models.TextField(blank=True, null=True)

    # Inquiry review status
    INQUIRY_STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("denied", "Denied"),
    ]
    inquiry_status = models.CharField(
        max_length=20, choices=INQUIRY_STATUS_CHOICES, default="pending"
    )
    inquiry_reviewed_at = models.DateTimeField(blank=True, null=True)

    # Document review status (after docs uploaded)
    FRANCHISE_STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("denied", "Denied"),
    ]
    franchise_status = models.CharField(
        max_length=20, choices=FRANCHISE_STATUS_CHOICES, default="pending"
    )
    franchise_reviewed_at = models.DateTimeField(blank=True, null=True)

    # ✅ Auto-generated company credentials
    company_email = models.EmailField(blank=True, null=True, unique=True)
    # company_password = models.CharField(max_length=100, blank=True, null=True)

    # Secure token for document upload link
    upload_token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    token_used = models.BooleanField(default=False)
    token_expires_at = models.DateTimeField(blank=True, null=True)  # ✅ expiry date

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Auto-set expiry if not already set
        if not self.token_expires_at:
            self.token_expires_at = timezone.now() + timedelta(days=3)  # default 7 days
        super().save(*args, **kwargs)

    def is_token_valid(self):
        """
        Returns True if the token is still valid (not expired and not used).
        """
        if self.token_used:
            return False
        if self.token_expires_at and timezone.now() > self.token_expires_at:
            return False
        return True

    def __str__(self):
        return f"{self.name} - {self.inquiry_status}/{self.franchise_status}"


# -------------------------
# Document Upload Handling
# -------------------------

def franchise_doc_upload_path(instance, filename, field_name):
    """
    Store documents under:
    franchise_docs/<user_email>/<field_name>.<ext>
    """
    base, ext = os.path.splitext(filename)
    return f"franchise_docs/{instance.inquiry.email}/{field_name}{ext}"


# Upload path functions for each document
def upload_to_aadhar_or_voter(instance, filename):
    return franchise_doc_upload_path(instance, filename, "aadhar_or_voter")


def upload_to_itr(instance, filename):
    return franchise_doc_upload_path(instance, filename, "itr_2025")


def upload_to_bank_statement(instance, filename):
    return franchise_doc_upload_path(instance, filename, "bank_statement")


def upload_to_net_worth(instance, filename):
    return franchise_doc_upload_path(instance, filename, "net_worth")


def upload_to_business_registration(instance, filename):
    return franchise_doc_upload_path(instance, filename, "business_registration")


def upload_to_gst_certificate(instance, filename):
    return franchise_doc_upload_path(instance, filename, "gst_certificate")


def upload_to_executive_summary(instance, filename):
    return franchise_doc_upload_path(instance, filename, "executive_summary")


class InquiryDocument(models.Model):
    inquiry = models.OneToOneField(  # 🔑 one inquiry → one document set
        FranchiseInquiry, on_delete=models.CASCADE, related_name="documents"
    )

    # Required documents
    aadhar_or_voter = models.FileField(
        upload_to=upload_to_aadhar_or_voter, blank=True, null=True
    )
    itr_2025 = models.FileField(upload_to=upload_to_itr, blank=True, null=True)
    bank_statement = models.FileField(upload_to=upload_to_bank_statement, blank=True, null=True)
    net_worth = models.FileField(upload_to=upload_to_net_worth, blank=True, null=True)
    business_registration = models.FileField(upload_to=upload_to_business_registration, blank=True, null=True)
    gst_certificate = models.FileField(upload_to=upload_to_gst_certificate, blank=True, null=True)
    executive_summary = models.FileField(upload_to=upload_to_executive_summary, blank=True, null=True)

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Documents for {self.inquiry.email}"
