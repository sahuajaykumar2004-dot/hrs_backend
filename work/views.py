# work/views.py
from rest_framework import generics, permissions,status
from .models import WorkInquiry
from django.contrib.auth import get_user_model
from .serializers import WorkInquirySerializer
User = get_user_model()
from rest_framework.response import Response

# -------------------------
# User Endpoints
# -------------------------
class CreateWorkInquiryView(generics.CreateAPIView):
    queryset = WorkInquiry.objects.all()
    serializer_class = WorkInquirySerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        email = request.data.get("email")

        if not email:
            return Response(
                {"detail": "Email is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 1. Check if Work Inquiry already exists for this email
        if WorkInquiry.objects.filter(email=email).exists():
            return Response(
                {"detail": "You have already submitted a Work Inquiry with this email."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 2. Check if account already exists with this email
        if User.objects.filter(email=email).exists():
            return Response(
                {"detail": "An account already exists with this email. Please log in instead."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 3. If checks passed → allow creation
        return super().create(request, *args, **kwargs)


class MyWorkInquiriesView(generics.ListAPIView):
    serializer_class = WorkInquirySerializer

    def get_queryset(self):
        email = self.request.user.email
        return WorkInquiry.objects.filter(email=email).order_by("-created_at")


class MyWorkInquiryDetailView(generics.RetrieveAPIView):
    serializer_class = WorkInquirySerializer

    def get_queryset(self):
        email = self.request.user.email
        return WorkInquiry.objects.filter(email=email)


# -------------------------
# Admin Endpoints
# -------------------------

class AllWorkInquiriesView(generics.ListAPIView):
    queryset = WorkInquiry.objects.all().order_by("-created_at")
    serializer_class = WorkInquirySerializer
    permission_classes = [permissions.IsAdminUser]


class WorkInquiryDetailView(generics.RetrieveAPIView):
    queryset = WorkInquiry.objects.all()
    serializer_class = WorkInquirySerializer
    permission_classes = [permissions.IsAdminUser]
