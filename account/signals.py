from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from .models import WorkInquiryProfile, PlacementInquiryProfile, FranchiseInquiryProfile, ResumeProfile

User = get_user_model()


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        if instance.user_type == User.UserType.WORK_INQUIRY:
            WorkInquiryProfile.objects.create(
                user=instance, company_name="", designation="")
        elif instance.user_type == User.UserType.PLACEMENT_INQUIRY:
            PlacementInquiryProfile.objects.create(
                user=instance, job_title="", experience_years=0, current_city="")
        elif instance.user_type == User.UserType.FRANCHISE_INQUIRY:
            FranchiseInquiryProfile.objects.create(
                user=instance, preferred_location="")
        elif instance.user_type == User.UserType.SUBMIT_RESUME:
            ResumeProfile.objects.create(
                user=instance, job_position="", resume_file=None, experience_years=0)
