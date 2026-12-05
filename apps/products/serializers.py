from rest_framework import serializers

from .models import Certification, Material, Product, ProductDocument


class MaterialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Material
        fields = ("id", "name", "quantity", "description")


class CertificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Certification
        fields = ("id", "name", "issuer", "identifier", "valid_from", "valid_to")


class ProductDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductDocument
        fields = ("id", "file", "file_type", "original_name", "size", "uploaded_by", "created_at")
        read_only_fields = ("id", "original_name", "size", "uploaded_by", "created_at")


class ProductSerializer(serializers.ModelSerializer):
    materials = MaterialSerializer(many=True, read_only=True)
    certifications = CertificationSerializer(many=True, read_only=True)
    documents = ProductDocumentSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = (
            "id",
            "organization",
            "name",
            "description",
            "sku",
            "status",
            "published_at",
            "public_id",
            "recycled_content",
            "recyclability",
            "energy_info",
            "created_by",
            "created_at",
            "updated_at",
            "materials",
            "certifications",
            "documents",
        )
        read_only_fields = (
            "id",
            "organization",
            "published_at",
            "public_id",
            "created_by",
            "created_at",
            "updated_at",
        )

    def validate_status(self, value):
        if value == Product.Status.PUBLISHED:
            raise serializers.ValidationError("Use the publish endpoint.")
        return value


class ScanSerializer(serializers.Serializer):
    user_agent = serializers.CharField(required=False, allow_blank=True, default="")

