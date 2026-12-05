from django.conf import settings
from django.db import models

from apps.accounts.models import Organization


class Product(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        READY = "ready", "Ready"
        PUBLISHED = "published", "Published"
        ARCHIVED = "archived", "Archived"

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="products",
    )
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    sku = models.CharField(max_length=100, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    published_at = models.DateTimeField(null=True, blank=True)
    public_id = models.UUIDField(null=True, blank=True, unique=True)
    recycled_content = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True
    )
    recyclability = models.CharField(max_length=100, blank=True)
    energy_info = models.CharField(max_length=255, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_products",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class Material(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="materials")
    name = models.CharField(max_length=255)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Certification(models.Model):
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="certifications"
    )
    name = models.CharField(max_length=255)
    issuer = models.CharField(max_length=255)
    identifier = models.CharField(max_length=255)
    valid_from = models.DateField(null=True, blank=True)
    valid_to = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.name


class ProductDocument(models.Model):
    class FileType(models.TextChoices):
        FILE = "file", "File"
        IMAGE = "image", "Image"

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="documents")
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="documents"
    )
    file = models.FileField(upload_to="product_documents/")
    file_type = models.CharField(max_length=20, choices=FileType.choices)
    original_name = models.CharField(max_length=255)
    size = models.FloatField()
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="uploaded_documents",
    )
    created_at = models.DateTimeField(auto_now_add=True)


class ScanEvent(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="scans")
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="scans"
    )
    scanned_at = models.DateTimeField(auto_now_add=True)
    user_agent = models.TextField(blank=True)
