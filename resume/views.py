from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .models import ResumeSubmission
from .serializers import ResumeSubmissionSerializer

User = get_user_model()


class CreateResumeSubmissionView(generics.CreateAPIView):
    queryset = ResumeSubmission.objects.all()
    serializer_class = ResumeSubmissionSerializer
    permission_classes = [permissions.AllowAny]  # Anyone can submit

    def create(self, request, *args, **kwargs):
        email = request.data.get("email")

        if not email:
            return Response(
                {"detail": "Email is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 1. Check if Resume already exists for this email
        if ResumeSubmission.objects.filter(email=email).exists():
            return Response(
                {"detail": "You have already submitted a Resume with this email."},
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



class MyResumeSubmissionView(generics.ListAPIView):
    serializer_class = ResumeSubmissionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Show only the resumes submitted with the logged-in user's email
        return ResumeSubmission.objects.filter(email=self.request.user.email)


# (Optional) If you want applicants to see only their uploaded resume details
class MyResumeDetailView(generics.RetrieveAPIView):
    serializer_class = ResumeSubmissionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return ResumeSubmission.objects.filter(email=self.request.user.email)


# -------------------------
# Admin Endpoints
# -------------------------
class AllResumeSubmissionsView(generics.ListAPIView):
    queryset = ResumeSubmission.objects.all().order_by("-submitted_at")
    serializer_class = ResumeSubmissionSerializer
    permission_classes = [permissions.IsAdminUser]


class ResumeSubmissionDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = ResumeSubmission.objects.all()
    serializer_class = ResumeSubmissionSerializer
    permission_classes = [permissions.IsAdminUser]
