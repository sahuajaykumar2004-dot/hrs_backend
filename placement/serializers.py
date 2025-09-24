# placement/serializers.py
from rest_framework import serializers
from .models import PlacementInquiry


class PlacementInquirySerializer(serializers.ModelSerializer):
    class Meta:
        model = PlacementInquiry
        fields = "__all__"
        read_only_fields = ["id", "created_at"]
