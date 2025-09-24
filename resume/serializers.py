from rest_framework import serializers
from .models import ResumeSubmission


class ResumeSubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeSubmission
        fields = "__all__"
        read_only_fields = ["submitted_at"]
