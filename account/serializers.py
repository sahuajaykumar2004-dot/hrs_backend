from rest_framework import serializers
from django.contrib.auth import authenticate, get_user_model
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth.tokens import default_token_generator
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, WorkInquiryProfile, PlacementInquiryProfile, FranchiseInquiryProfile, ResumeProfile

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "phone", "address",
                  "profile_picture", "user_type"]
        read_only_fields = ["email", "user_type"]


class UserDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "phone", "address",
                  "profile_picture", "user_type", "is_active"]


class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get("email")
        password = data.get("password")
        user = authenticate(request=self.context.get(
            'request'), email=email, password=password)
        if not user:
            raise serializers.ValidationError("Invalid email or password")
        if not user.is_active:
            raise serializers.ValidationError("User account is disabled")
        refresh = RefreshToken.for_user(user)
        return {
            "user": UserDetailSerializer(user).data,
            "tokens": {
                "refresh": str(refresh),
                "access": str(refresh.access_token),
            },
        }


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)


class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError(
                "User with this email does not exist.")
        return value


class ResetPasswordSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True)

    def validate(self, data):
        try:
            uid = urlsafe_base64_decode(data.get("uid")).decode()
            user = User.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            raise serializers.ValidationError("Invalid user identifier")
        if not default_token_generator.check_token(user, data.get("token")):
            raise serializers.ValidationError("Invalid or expired token")
        data["user"] = user
        return data

    def save(self):
        user = self.validated_data["user"]
        new_password = self.validated_data["new_password"]
        user.set_password(new_password)
        user.save()
        return user


class ProfilePictureSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["profile_picture"]


class WorkInquiryProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkInquiryProfile
        fields = "__all__"
        read_only_fields = ["user"]


class PlacementInquiryProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlacementInquiryProfile
        fields = "__all__"
        read_only_fields = ["user"]


class FranchiseInquiryProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = FranchiseInquiryProfile
        fields = "__all__"
        read_only_fields = ["user"]


class ResumeProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeProfile
        fields = "__all__"
        read_only_fields = ["user"]


class WorkInquiryProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkInquiryProfile
        fields = "__all__"
        read_only_fields = ["user"]


class PlacementInquiryProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlacementInquiryProfile
        fields = "__all__"
        read_only_fields = ["user"]


class FranchiseInquiryProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = FranchiseInquiryProfile
        fields = "__all__"
        read_only_fields = ["user"]


class ResumeProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeProfile
        fields = "__all__"
        read_only_fields = ["user"]
