from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.core.mail import send_mail
from rest_framework import generics, permissions, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken, TokenError
from .serializers import (
    UserLoginSerializer, UserDetailSerializer, ChangePasswordSerializer, ForgotPasswordSerializer, ResetPasswordSerializer, ProfilePictureSerializer,
    WorkInquiryProfileSerializer, PlacementInquiryProfileSerializer, FranchiseInquiryProfileSerializer, ResumeProfileSerializer,
)
from .models import User, WorkInquiryProfile, PlacementInquiryProfile, FranchiseInquiryProfile, ResumeProfile
from django.conf import settings
User = get_user_model()


class IsAdminUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_staff


class UserLoginView(generics.GenericAPIView):
    serializer_class = UserLoginSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(
            data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data, status=status.HTTP_200_OK)


class LogoutView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        refresh_token = request.data.get("refresh")

        if not refresh_token:
            return Response({"detail": "Refresh token required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({"detail": "Logout successful"}, status=status.HTTP_205_RESET_CONTENT)
        except TokenError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception:
            return Response({"detail": "Invalid token"}, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(generics.UpdateAPIView):
    serializer_class = ChangePasswordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def update(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        if not user.check_password(serializer.validated_data["old_password"]):
            return Response({"old_password": "Wrong password."}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(serializer.validated_data["new_password"])
        user.save()
        return Response({"detail": "Password updated successfully"}, status=status.HTTP_200_OK)

    # Allow POST for convenience: route POST to the same update logic
    def post(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)


class UserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserDetailSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class ProfilePictureView(generics.UpdateAPIView):
    serializer_class = ProfilePictureSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class ForgotPasswordView(generics.GenericAPIView):
    serializer_class = ForgotPasswordSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"detail": "User with this email does not exist."}, status=status.HTTP_404_NOT_FOUND)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        frontend_url = getattr(settings, "FRONTEND_URL", "http://localhost:5500")
        reset_link = f"{frontend_url}/reset-password.html?uid={uid}&token={token}"
        send_mail(
            subject="Password Reset Request",
            message=f"Click the link to reset your password: {reset_link}",
            from_email=None,
            recipient_list=[email],
        )
        return Response({"detail": "Password reset link sent to email"}, status=status.HTTP_200_OK)


class ResetPasswordView(generics.GenericAPIView):
    serializer_class = ResetPasswordSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        uid = serializer.validated_data["uid"]
        token = serializer.validated_data["token"]
        new_password = serializer.validated_data["new_password"]
        from django.utils.http import urlsafe_base64_decode
        try:
            uid = urlsafe_base64_decode(uid).decode()
            user = User.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response({"detail": "Invalid UID"}, status=status.HTTP_400_BAD_REQUEST)
        if not default_token_generator.check_token(user, token):
            return Response({"detail": "Invalid or expired token"}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(new_password)
        user.save()
        return Response({"detail": "Password has been reset successfully"}, status=status.HTTP_200_OK)


class WorkInquiryProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = WorkInquiryProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.work_inquiry_profile


class PlacementInquiryProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = PlacementInquiryProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.placement_inquiry_profile


class FranchiseInquiryProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = FranchiseInquiryProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.franchise_inquiry_profile


class ResumeProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = ResumeProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.resume_profile


class AllUsersView(generics.ListAPIView):
    queryset = User.objects.all()
    serializer_class = UserDetailSerializer
    permission_classes = [IsAdminUser]


class AllWorkInquiriesView(generics.ListAPIView):
    queryset = WorkInquiryProfile.objects.all()
    serializer_class = WorkInquiryProfileSerializer
    permission_classes = [IsAdminUser]


class AllPlacementInquiriesView(generics.ListAPIView):
    queryset = PlacementInquiryProfile.objects.all()
    serializer_class = PlacementInquiryProfileSerializer
    permission_classes = [IsAdminUser]


class AllFranchiseInquiriesView(generics.ListAPIView):
    queryset = FranchiseInquiryProfile.objects.all()
    serializer_class = FranchiseInquiryProfileSerializer
    permission_classes = [IsAdminUser]


class AllResumesView(generics.ListAPIView):
    queryset = ResumeProfile.objects.all()
    serializer_class = ResumeProfileSerializer
    permission_classes = [IsAdminUser]


class WorkInquiryProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = WorkInquiryProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.work_inquiry_profile


class PlacementInquiryProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = PlacementInquiryProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.placement_inquiry_profile


class FranchiseInquiryProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = FranchiseInquiryProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.franchise_inquiry_profile


class ResumeProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = ResumeProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.resume_profile
