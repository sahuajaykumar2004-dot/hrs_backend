from django.contrib import admin
from .models import ResumeSubmission


@admin.register(ResumeSubmission)
class ResumeSubmissionAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "email",
        "phone",
        "job_position",
        "experience",
        "submitted_at",
    )
    list_filter = ("job_position", "experience", "submitted_at")
    search_fields = ("full_name", "email", "phone", "job_position")
    readonly_fields = ("submitted_at",)
