# work/urls.py
from django.urls import path
from .views import (
    CreateWorkInquiryView,
    MyWorkInquiriesView,
    MyWorkInquiryDetailView,
    AllWorkInquiriesView,
    WorkInquiryDetailView,
)

urlpatterns = [
    # -------------------------
    # User Endpoints
    # -------------------------
    path("create/", CreateWorkInquiryView.as_view(), name="create-work-inquiry"),
    path("my-inquiries/", MyWorkInquiriesView.as_view(), name="my-work-inquiries"),
    path("my-inquiries/<int:pk>/", MyWorkInquiryDetailView.as_view(),
         name="my-work-inquiry-detail"),

    # -------------------------
    # Admin Endpoints
    # -------------------------
    path("admin/inquiries/", AllWorkInquiriesView.as_view(),
         name="all-work-inquiries"),
    path("admin/inquiries/<int:pk>/",
         WorkInquiryDetailView.as_view(), name="work-inquiry-detail"),
]
