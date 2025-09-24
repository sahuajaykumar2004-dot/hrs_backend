# work/admin.py
from django.contrib import admin
from .models import WorkInquiry


@admin.register(WorkInquiry)
class WorkInquiryAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "company_name",
        "designation",
        "email",
        "mobile",
        "service",
        "country",
        "state",
        "district",
        "created_at",
    )
    list_filter = ("service", "country", "state", "district", "created_at")
    search_fields = ("name", "company_name", "designation", "email", "mobile")
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)

    fieldsets = (
        ("Personal Info", {
            "fields": ("name", "designation", "mobile", "email")
        }),
        ("Company Info", {
            "fields": ("company_name",)
        }),
        ("Location Info", {
            "fields": ("country", "state", "district", "address")
        }),
        ("Service Inquiry", {
            "fields": ("service", "message")
        }),
        ("System", {
            "fields": ("created_at",)
        }),
    )
