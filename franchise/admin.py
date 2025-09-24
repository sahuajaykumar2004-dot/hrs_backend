from django.contrib import admin
from .models import FranchiseInquiry, InquiryDocument


class InquiryDocumentInline(admin.StackedInline):
    model = InquiryDocument
    extra = 0
    can_delete = False
    readonly_fields = ("uploaded_at",)
    fields = (
        "aadhar_or_voter",
        "itr_2025",
        "bank_statement",
        "net_worth",
        "business_registration",
        "gst_certificate",
        "executive_summary",
        "uploaded_at",
    )


@admin.register(FranchiseInquiry)
class FranchiseInquiryAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "email",
        "mobile_no",
        "country",
        "state",
        "district",
        "company_email",      # ✅ show company email
        "inquiry_status",
        "franchise_status",
        "upload_token",
        "token_used",
        "token_expires_at",
        "token_is_valid",
        "created_at",
        "updated_at",
    )
    list_filter = (
        "inquiry_status",
        "franchise_status",
        "country",
        "state",
    )
    search_fields = (
        "name",
        "email",
        "mobile_no",
        "country",
        "state",
        "district",
        "company_email",   # ✅ searchable
    )
    readonly_fields = (
        "created_at",
        "updated_at",
        "upload_token",
        "company_email",   # ✅ prevent manual editing
    )
    date_hierarchy = "created_at"
    ordering = ("-created_at",)
    list_per_page = 50
    list_select_related = ("documents",)
    inlines = [InquiryDocumentInline]

    def token_is_valid(self, obj):
        return obj.is_token_valid()
    token_is_valid.boolean = True
    token_is_valid.short_description = "Token valid"


@admin.register(InquiryDocument)
class InquiryDocumentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "inquiry",
        "aadhar_or_voter",
        "itr_2025",
        "bank_statement",
        "net_worth",
        "business_registration",
        "gst_certificate",
        "executive_summary",
        "uploaded_at",
    )
    search_fields = ("inquiry__email", "inquiry__name")
    readonly_fields = ("uploaded_at",)
    list_filter = ("uploaded_at",)
    autocomplete_fields = ("inquiry",)
    list_select_related = ("inquiry",)
