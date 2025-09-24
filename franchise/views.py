from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError
from django.conf import settings
import os

from .models import FranchiseInquiry, InquiryDocument
from django.contrib.auth import get_user_model
from .serializers import (
    FranchiseInquiryCreateSerializer,
    FranchiseInquiryAdminSerializer,
    MyFranchiseInquirySerializer,
    InquiryDocumentSerializer,
     ApprovedFranchiseSerializer,
)

User = get_user_model()


# -------------------------
# USER VIEWS
# -------------------------
class CreateFranchiseInquiryView(generics.CreateAPIView):
    """
    Allows a user to submit a new franchise inquiry
    """
    serializer_class = FranchiseInquiryCreateSerializer
    permission_classes = [permissions.AllowAny]  # public can submit

    def create(self, request, *args, **kwargs):
        email = request.data.get("email")

        # 🔍 Check if user already exists
        user = User.objects.filter(email=email).first()
        if user:
            # Case 1: Franchise already applied
            if hasattr(user, "franchise_inquiry_profile"):
                return Response(
                    {"detail": "You have already submitted a Franchise Inquiry with this email."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Case 2: User exists, but trying new inquiry with same email
            return Response(
                {"detail": "We already have an account with this email. Please log in to continue."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # If no user exists, proceed with normal flow
        return super().create(request, *args, **kwargs)


class MyFranchiseInquiryView(generics.RetrieveAPIView):
    """
    Retrieve a user's own inquiry (lookup by email)
    """
    serializer_class = MyFranchiseInquirySerializer
    permission_classes = [permissions.AllowAny]

    def get_object(self):
        email = self.request.query_params.get("email")
        if not email:
            raise ValidationError({"detail": "Email is required"})
        return get_object_or_404(FranchiseInquiry, email=email)


class MyDocumentsView(generics.ListAPIView):
    """
    View all documents uploaded for a user's inquiry
    """
    serializer_class = InquiryDocumentSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        email = self.request.query_params.get("email")
        return InquiryDocument.objects.filter(inquiry__email=email)


# -------------------------
# ADMIN VIEWS
# -------------------------
class AllFranchiseInquiriesView(generics.ListCreateAPIView):
    """
    Admin can list all inquiries or create new ones (if needed).
    """
    queryset = FranchiseInquiry.objects.all().order_by("-created_at")
    serializer_class = FranchiseInquiryAdminSerializer
    permission_classes = [permissions.IsAdminUser]


class FranchiseInquiryDetailView(generics.RetrieveUpdateAPIView):
    """
    Admin can approve/deny inquiry & franchise sections (timestamps auto-update).
    """
    queryset = FranchiseInquiry.objects.all()
    serializer_class = FranchiseInquiryAdminSerializer
    permission_classes = [permissions.IsAdminUser]


class AllInquiryDocumentsView(generics.ListAPIView):
    """
    Admin can see all documents
    """
    queryset = InquiryDocument.objects.all().order_by("-uploaded_at")
    serializer_class = InquiryDocumentSerializer
    permission_classes = [permissions.IsAdminUser]


# -------------------------
# PUBLIC UPLOAD (TOKEN BASED)
# -------------------------
class UploadDocumentView(generics.CreateAPIView):
    serializer_class = InquiryDocumentSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        token = request.query_params.get("token")
        if not token:
            return Response(
                {"detail": "Upload token is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        inquiry = get_object_or_404(FranchiseInquiry, upload_token=token)

        # ✅ Check if token is still valid
        if not inquiry.is_token_valid():
            return Response(
                {"detail": "Upload link has expired or is no longer valid."},
                status=status.HTTP_403_FORBIDDEN
            )

        # 🔑 Either update existing or create new
        instance = InquiryDocument.objects.filter(inquiry=inquiry).first()

        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save(inquiry=inquiry)

        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_200_OK, headers=headers)



# -------------------------
# VIEW DOCUMENTS (USER OR ADMIN)
# -------------------------
class UserOrAdminDocumentsView(generics.RetrieveAPIView):
    """
    Retrieve the uploaded documents.

    - Users (unauthenticated) must provide a valid upload token via ?token=...
    - Admins (authenticated staff) can retrieve by ?inquiry_id=... or ?email=...
    """
    serializer_class = InquiryDocumentSerializer
    permission_classes = [permissions.AllowAny]

    def get_object(self):
        # Admin path: authenticated staff can fetch by inquiry id or email
        user = getattr(self.request, "user", None)
        if user and user.is_authenticated and user.is_staff:
            inquiry_id = self.request.query_params.get("inquiry_id")
            email = self.request.query_params.get("email")
            if inquiry_id:
                inquiry = get_object_or_404(FranchiseInquiry, pk=inquiry_id)
            elif email:
                inquiry = get_object_or_404(FranchiseInquiry, email=email)
            else:
                raise ValidationError({"detail": "Provide inquiry_id or email for admin access."})
            return get_object_or_404(InquiryDocument, inquiry=inquiry)

        # User path: token-based access
        token = self.request.query_params.get("token")
        if not token:
            raise ValidationError({"detail": "Token is required to view documents."})
        inquiry = get_object_or_404(FranchiseInquiry, upload_token=token)
        return get_object_or_404(InquiryDocument, inquiry=inquiry)


# -------------------------
# ADMIN — LIST ALL FRANCHISE DOC FOLDERS/FILES
# -------------------------
class AdminAllFranchiseDocsView(generics.GenericAPIView):
    """
    Admin-only list of all uploaded franchise documents grouped by inquiry/email.
    Returns per-inquiry file URLs for every available document field.
    """
    permission_classes = [permissions.IsAdminUser]

    def get(self, request, *args, **kwargs):
        documents = InquiryDocument.objects.select_related("inquiry").order_by("-uploaded_at")

        def abs_file_url(file_field):
            if file_field and hasattr(file_field, "url"):
                return request.build_absolute_uri(file_field.url)
            return None

        data = []
        for doc in documents:
            data.append({
                "inquiry_id": doc.inquiry.id,
                "email": doc.inquiry.email,
                "uploaded_at": doc.uploaded_at,
                "files": {
                    "aadhar_or_voter": abs_file_url(doc.aadhar_or_voter),
                    "itr_2025": abs_file_url(doc.itr_2025),
                    "bank_statement": abs_file_url(doc.bank_statement),
                    "net_worth": abs_file_url(doc.net_worth),
                    "business_registration": abs_file_url(doc.business_registration),
                    "gst_certificate": abs_file_url(doc.gst_certificate),
                    "executive_summary": abs_file_url(doc.executive_summary),
                }
            })

        return Response(data, status=status.HTTP_200_OK)



class ApprovedFranchisesView(generics.ListAPIView):
    """
    List only approved franchises with limited fields
    """
    serializer_class = ApprovedFranchiseSerializer
    permission_classes = [permissions.AllowAny]  # or IsAdminUser if you want to restrict

    def get_queryset(self):
        return FranchiseInquiry.objects.filter(franchise_status="approved")        