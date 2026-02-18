from django.contrib.auth.models import User
from rest_framework import serializers

from .models import JobApplication, Resume


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ("id", "username", "email", "password")

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class ResumeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resume
        fields = ("id", "file", "uploaded_at")
        read_only_fields = ("id", "uploaded_at")


class JobApplicationSerializer(serializers.ModelSerializer):
    resume = ResumeSerializer(read_only=True)
    resume_id = serializers.PrimaryKeyRelatedField(
        source="resume",
        queryset=Resume.objects.all(),
        write_only=True,
        allow_null=True,
        required=False,
    )

    class Meta:
        model = JobApplication
        fields = (
            "id",
            "company_name",
            "role",
            "date_applied",
            "status",
            "interview_date",
            "follow_up_date",
            "notes",
            "resume",
            "resume_id",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at", "follow_up_date")


