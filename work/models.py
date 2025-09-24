# work/models.py
from django.db import models


class WorkInquiry(models.Model):
    SERVICE_CHOICES = [
        ("recruitment_staffing", "Recruitment & Staffing"),
        ("payroll_processing", "Payroll Processing"),
        ("employee_onboarding", "Employee Onboarding"),
        ("compliance_legal_support", "Compliance & Legal Support"),
        ("training_development", "Training & Development"),
        ("performance_management", "Performance Management"),
        ("hr_consulting", "HR Consulting"),
        ("employee_benefits", "Employee Benefits Management"),
        ("outsourcing_hr", "Outsourcing HR Functions"),
        ("workforce_planning", "Workforce Planning"),
        ("others", "Others"),
    ]

    name = models.CharField(max_length=255)
    company_name = models.CharField(max_length=255)
    designation = models.CharField(max_length=255)
    mobile = models.CharField(max_length=20)
    email = models.EmailField()
    country = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    service = models.CharField(max_length=50, choices=SERVICE_CHOICES)
    address = models.TextField()
    message = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.service}"
