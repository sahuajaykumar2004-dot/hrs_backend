from django.db import models
from django.core.validators import FileExtensionValidator


class ResumeSubmission(models.Model):
    full_name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    job_position = models.CharField(max_length=255)
    resume = models.FileField(
        upload_to="resumes/",
        validators=[FileExtensionValidator(
            allowed_extensions=["pdf", "doc", "docx"])]
    )
    experience = models.PositiveIntegerField(help_text="Experience in years")
    address = models.TextField()

    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} - {self.job_position}"
