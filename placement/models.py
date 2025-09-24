# placement/models.py
from django.db import models


class PlacementInquiry(models.Model):
    candidate_name = models.CharField(max_length=255)
    mobile = models.CharField(max_length=20)
    email = models.EmailField()
    job_title = models.CharField(max_length=255)
    experience = models.PositiveIntegerField(help_text="Years of experience")
    education = models.CharField(max_length=255, blank=True, null=True)
    last_company = models.CharField(max_length=255, blank=True, null=True)
    last_role = models.CharField(max_length=255, blank=True, null=True)
    current_city = models.CharField(max_length=255, blank=True, null=True)
    preferred_city = models.CharField(max_length=255, blank=True, null=True)
    current_ctc = models.CharField(max_length=100, blank=True, null=True)
    expected_ctc = models.CharField(max_length=100, blank=True, null=True)
    notice_period = models.CharField(max_length=100, blank=True, null=True)
    work_details = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.candidate_name} - {self.job_title}"
