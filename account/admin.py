# account/admin.py

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User,
    WorkInquiryProfile,
    PlacementInquiryProfile,
    FranchiseInquiryProfile,
    ResumeProfile,
)


# ------------------------
# Custom User Admin
# ------------------------
class UserAdmin(BaseUserAdmin):
    list_display = ("email", "user_type", "is_staff",
                    "is_active", "date_joined")
    list_filter = ("user_type", "is_staff", "is_active")
    search_fields = ("email", "phone", "address")
    ordering = ("-date_joined",)

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal info", {"fields": ("phone", "address", "profile_picture")}),
        ("User Type", {"fields": ("user_type",)}),
        ("Permissions", {
            "fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")
        }),
        # remove date_joined from here
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "password1", "password2", "user_type", "is_staff", "is_active"),
        }),
    )

    readonly_fields = ("date_joined", "last_login")  # ✅ mark as readonly


# ------------------------
# Profile Inlines (Optional)
# ------------------------
class WorkInquiryProfileInline(admin.StackedInline):
    model = WorkInquiryProfile
    can_delete = False


class PlacementInquiryProfileInline(admin.StackedInline):
    model = PlacementInquiryProfile
    can_delete = False


class FranchiseInquiryProfileInline(admin.StackedInline):
    model = FranchiseInquiryProfile
    can_delete = False


class ResumeProfileInline(admin.StackedInline):
    model = ResumeProfile
    can_delete = False


# Attach profiles to User in Admin
class UserWithProfilesAdmin(UserAdmin):
    inlines = [
        WorkInquiryProfileInline,
        PlacementInquiryProfileInline,
        FranchiseInquiryProfileInline,
        ResumeProfileInline,
    ]


# ------------------------
# Register Models
# ------------------------
admin.site.register(User, UserWithProfilesAdmin)
admin.site.register(WorkInquiryProfile)
admin.site.register(PlacementInquiryProfile)
admin.site.register(FranchiseInquiryProfile)
admin.site.register(ResumeProfile)
