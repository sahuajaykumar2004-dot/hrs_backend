from django.urls import path
from .views import (
    UserLoginView, LogoutView, ChangePasswordView, ForgotPasswordView, ResetPasswordView,
    UserProfileView, ProfilePictureView,
    WorkInquiryProfileView, PlacementInquiryProfileView, FranchiseInquiryProfileView, ResumeProfileView,
    AllUsersView, AllWorkInquiriesView, AllPlacementInquiriesView, AllFranchiseInquiriesView, AllResumesView,
)

urlpatterns = [
    path("login/", UserLoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("change-password/", ChangePasswordView.as_view(), name="change-password"),
    path("forgot-password/", ForgotPasswordView.as_view(), name="forgot-password"),
    path("reset-password/", ResetPasswordView.as_view(), name="reset-password"),
    path("profile/", UserProfileView.as_view(), name="profile"),
    path("profile/picture/", ProfilePictureView.as_view(), name="profile-picture"),
    path("inquiry/work/", WorkInquiryProfileView.as_view(), name="work-inquiry"),
    path("inquiry/placement/", PlacementInquiryProfileView.as_view(),
         name="placement-inquiry"),
    path("inquiry/franchise/", FranchiseInquiryProfileView.as_view(),
         name="franchise-inquiry"),
    path("inquiry/resume/", ResumeProfileView.as_view(), name="resume-inquiry"),
    path("admin/users/", AllUsersView.as_view(), name="all-users"),
    path("admin/work-inquiries/", AllWorkInquiriesView.as_view(),
         name="all-work-inquiries"),
    path("admin/placement-inquiries/", AllPlacementInquiriesView.as_view(),
         name="all-placement-inquiries"),
    path("admin/franchise-inquiries/", AllFranchiseInquiriesView.as_view(),
         name="all-franchise-inquiries"),
    path("admin/resumes/", AllResumesView.as_view(), name="all-resumes"),
]
