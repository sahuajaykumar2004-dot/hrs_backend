# placement/urls.py
from django.urls import path
from .views import (
    CreatePlacementInquiryView,
    MyPlacementInquiryListView,
    MyPlacementInquiryDetailView,
    AllPlacementInquiriesView,
    PlacementInquiryDetailView,
)

urlpatterns = [
    # -------------------------
    # User Endpoints
    # -------------------------
    path("create/", CreatePlacementInquiryView.as_view(), name="create-placement"),
    path("my-inquiries/", MyPlacementInquiryListView.as_view(),
         name="my-placement-inquiries"),
    path("my-inquiries/<int:pk>/", MyPlacementInquiryDetailView.as_view(),
         name="my-placement-detail"),

    # -------------------------
    # Admin Endpoints
    # -------------------------
    path("admin/inquiries/", AllPlacementInquiriesView.as_view(),
         name="all-placement-inquiries"),
    path("admin/inquiries/<int:pk>/", PlacementInquiryDetailView.as_view(),
         name="placement-inquiry-detail"),
]
