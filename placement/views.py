from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .models import PlacementInquiry
from .serializers import PlacementInquirySerializer

User = get_user_model()


# -------------------------
# User Endpoints
# -------------------------

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .models import PlacementInquiry
from .serializers import PlacementInquirySerializer

User = get_user_model()


class CreatePlacementInquiryView(generics.CreateAPIView):
    queryset = PlacementInquiry.objects.all()
    serializer_class = PlacementInquirySerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        email = request.data.get("email")

        if not email:
            return Response(
                {"detail": "Email is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 1. Check if Placement Inquiry already exists for this email
        if PlacementInquiry.objects.filter(email=email).exists():
            return Response(
                {"detail": "You have already submitted a Placement Inquiry with this email."},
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



class MyPlacementInquiryListView(generics.ListAPIView):
    serializer_class = PlacementInquirySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return PlacementInquiry.objects.filter(email=self.request.user.email)


class MyPlacementInquiryDetailView(generics.RetrieveAPIView):
    serializer_class = PlacementInquirySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return PlacementInquiry.objects.filter(email=self.request.user.email)


# -------------------------
# Admin Endpoints
# -------------------------

class AllPlacementInquiriesView(generics.ListAPIView):
    queryset = PlacementInquiry.objects.all().order_by("-created_at")
    serializer_class = PlacementInquirySerializer
    permission_classes = [permissions.IsAdminUser]


class PlacementInquiryDetailView(generics.RetrieveAPIView):
    queryset = PlacementInquiry.objects.all()
    serializer_class = PlacementInquirySerializer
    permission_classes = [permissions.IsAdminUser]
