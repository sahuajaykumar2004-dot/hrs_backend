# work/serializers.py
from rest_framework import serializers
from .models import WorkInquiry


class WorkInquirySerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkInquiry
        fields = "__all__"
        read_only_fields = ["id", "created_at"]
