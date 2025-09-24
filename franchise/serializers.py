from rest_framework import serializers
from django.utils import timezone
from .models import FranchiseInquiry, InquiryDocument


# -------------------------
# User creates an inquiry
# -------------------------
class FranchiseInquiryCreateSerializer(serializers.ModelSerializer):
    """Used when user submits a new franchise inquiry"""
    class Meta:
        model = FranchiseInquiry
        fields = [
            "id", "name", "email", "mobile_no", "country",
            "state", "district", "address", "message",
            "created_at"
        ]
        read_only_fields = ["id", "created_at"]


# -------------------------
# Admin manages inquiry
# -------------------------
class FranchiseInquiryAdminSerializer(serializers.ModelSerializer):
    """For admin — can update statuses, timestamps auto-update"""
    class Meta:
        model = FranchiseInquiry
        fields = "__all__"
        read_only_fields = [
            "id", "upload_token", "token_used",
            "created_at", "updated_at"
        ]

    def update(self, instance, validated_data):
        # Update timestamps if statuses change
        if "inquiry_status" in validated_data and validated_data["inquiry_status"] != instance.inquiry_status:
            instance.inquiry_reviewed_at = timezone.now()

        if "franchise_status" in validated_data and validated_data["franchise_status"] != instance.franchise_status:
            instance.franchise_reviewed_at = timezone.now()

        return super().update(instance, validated_data)


# -------------------------
# User dashboard view
# -------------------------
class MyFranchiseInquirySerializer(serializers.ModelSerializer):
    """For user dashboard — includes statuses and timestamps"""
    class Meta:
        model = FranchiseInquiry
        exclude = ("upload_token", "token_used")


# -------------------------
# Documents
# -------------------------
class InquiryDocumentSerializer(serializers.ModelSerializer):
   

    class Meta:
        model = InquiryDocument
        fields = "__all__"  # keep everything
        read_only_fields = ["inquiry", "uploaded_at"]


class ApprovedFranchiseSerializer(serializers.ModelSerializer):
    class Meta:
        model = FranchiseInquiry
        fields = ["name", "country", "state", "district", "company_email","address"]


    