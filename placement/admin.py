# placement/admin.py
from django.contrib import admin
from .models import PlacementInquiry


@admin.register(PlacementInquiry)
class PlacementInquiryAdmin(admin.ModelAdmin):
    list_display = (
        "candidate_name",
        "email",
        "mobile",
        "job_title",
        "experience",
        "current_city",
        "preferred_city",
        "created_at",
    )
    list_filter = ("job_title", "experience", "current_city",
                   "preferred_city", "created_at")
    search_fields = ("candidate_name", "email", "mobile",
                     "job_title", "last_company", "current_city")
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)

    fieldsets = (
        ("Candidate Info", {
            "fields": ("candidate_name", "mobile", "email")
        }),
        ("Job & Career", {
            "fields": ("job_title", "experience", "education", "last_company", "last_role")
        }),
        ("Location & Preference", {
            "fields": ("current_city", "preferred_city")
        }),
        ("Compensation", {
            "fields": ("current_ctc", "expected_ctc", "notice_period")
        }),
        ("Work Details", {
            "fields": ("work_details",)
        }),
        ("System", {
            "fields": ("created_at",)
        }),
    )
