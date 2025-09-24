from django.urls import path
from .views import (
    # User
    CreateFranchiseInquiryView,
    MyFranchiseInquiryView,
    MyDocumentsView,

    # Public (token-based upload)
    UploadDocumentView,
    UserOrAdminDocumentsView,

    # Admin
    AdminAllFranchiseDocsView,

    # Admin
    AllFranchiseInquiriesView,
    FranchiseInquiryDetailView,
    AllInquiryDocumentsView,
    ApprovedFranchisesView,
)

urlpatterns = [
    # -------------------------
    # Public Upload (Token-based)
    # -------------------------
    path("upload-documents/", UploadDocumentView.as_view(),
         name="franchise-upload-documents"),
    path("documents/", UserOrAdminDocumentsView.as_view(),
         name="franchise-documents-view"),

    # -------------------------
    # User Endpoints
    # -------------------------
    path("create/", CreateFranchiseInquiryView.as_view(),
         name="create-franchise-inquiry"),
    path("my-inquiry/", MyFranchiseInquiryView.as_view(),
         name="my-franchise-inquiry"),
    path("my-documents/", MyDocumentsView.as_view(),
         name="my-franchise-documents"),

    # -------------------------
    # Admin Endpoints
    # -------------------------
    path("admin/inquiries/", AllFranchiseInquiriesView.as_view(),
         name="all-franchise-inquiries"),
    path("admin/inquiries/<int:pk>/", FranchiseInquiryDetailView.as_view(),
         name="franchise-inquiry-detail"),
    path("admin/documents/", AllInquiryDocumentsView.as_view(),
         name="all-franchise-documents"),
    path("admin/franchise-docs/", AdminAllFranchiseDocsView.as_view(),
         name="admin-all-franchise-docs"),
    # -------------------------
    # Public Endpoints
    # -------------------------
    path("franchises/approved/", ApprovedFranchisesView.as_view(), name="approved-franchises"),
]
