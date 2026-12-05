from django.contrib import admin

from .models import Certification, Material, Product, ProductDocument, ScanEvent


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "organization", "status", "public_id")


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ("name", "product", "quantity")


@admin.register(Certification)
class CertificationAdmin(admin.ModelAdmin):
    list_display = ("name", "product", "issuer")


@admin.register(ProductDocument)
class ProductDocumentAdmin(admin.ModelAdmin):
    list_display = ("original_name", "product", "file_type")


@admin.register(ScanEvent)
class ScanEventAdmin(admin.ModelAdmin):
    list_display = ("product", "organization", "scanned_at")
