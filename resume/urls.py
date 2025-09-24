from django.urls import path
from .views import (
    CreateResumeSubmissionView,
    MyResumeSubmissionView,
    MyResumeDetailView,
    AllResumeSubmissionsView,
    ResumeSubmissionDetailView,
)

urlpatterns = [
    # -------------------------
    # User Endpoints
    # -------------------------
    path("create/", CreateResumeSubmissionView.as_view(), name="create-resume"),
    path("my-resume/", MyResumeSubmissionView.as_view(), name="my-resume"),
    path("my-resume/<int:pk>/", MyResumeDetailView.as_view(),
         name="my-resume-detail"),

    # -------------------------
    # Admin Endpoints
    # -------------------------
    path("admin/resumes/", AllResumeSubmissionsView.as_view(), name="all-resumes"),
    path("admin/resumes/<int:pk>/",
         ResumeSubmissionDetailView.as_view(), name="resume-detail"),
]
