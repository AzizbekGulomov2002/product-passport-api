from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Organization

User = get_user_model()


class OrganizationCreateSerializer(serializers.Serializer):
    organization_name = serializers.CharField(max_length=255)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)

    def create(self, validated_data):
        organization = Organization.objects.create(
            name=validated_data["organization_name"]
        )
        user = User.objects.create_user(
            email=validated_data["email"].lower(),
            password=validated_data["password"],
            organization=organization,
            role=User.Role.ADMIN,
        )
        return {"organization": organization, "user": user}

    def validate_email(self, value):
        email = value.lower()
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError("Email already exists.")
        return email



class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8, required=False)

    class Meta:
        model = User
        fields = ("id", "email", "password", "role", "is_active", "created_at", "organization")
        read_only_fields = ("id", "created_at", "organization")

    def create(self, validated_data):
        return User.objects.create_user(
            email=validated_data["email"].lower(),
            password=validated_data["password"],
            role=validated_data.get("role", User.Role.EDITOR),
            is_active=validated_data.get("is_active", True),
            organization=self.context["request"].user.organization,
        )

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance
