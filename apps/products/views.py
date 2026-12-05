import uuid

from django.db.models import Count
from django.db.models.functions import TruncDate
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import generics, status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.accounts.permissions import IsAdmin, IsAdminOrEditor

from .models import Certification, Material, Product, ProductDocument, ScanEvent
from .serializers import (
    CertificationSerializer,
    MaterialSerializer,
    ProductDocumentSerializer,
    ProductSerializer,
    ScanSerializer,
)


class ProductListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsAdminOrEditor]
    serializer_class = ProductSerializer

    def get_queryset(self):
        return Product.objects.filter(organization=self.request.user.organization)

    def perform_create(self, serializer):
        serializer.save(
            organization=self.request.user.organization,
            created_by=self.request.user,
        )


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, IsAdminOrEditor]
    serializer_class = ProductSerializer

    def get_queryset(self):
        return Product.objects.filter(organization=self.request.user.organization)

    def perform_destroy(self, instance):
        instance.status = Product.Status.ARCHIVED
        instance.save(update_fields=["status", "updated_at"])


class ProductPublishView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    serializer_class = ProductSerializer

    def post(self, request, pk):
        product = get_object_or_404(
            Product, pk=pk, organization=request.user.organization
        )
        if not product.public_id:
            product.public_id = uuid.uuid4()
        product.status = Product.Status.PUBLISHED
        product.published_at = timezone.now()
        product.save(update_fields=["public_id", "status", "published_at", "updated_at"])
        return Response(self.get_serializer(product).data)


class MaterialListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsAdminOrEditor]
    serializer_class = MaterialSerializer

    def get_product(self):
        return get_object_or_404(
            Product,
            pk=self.kwargs["product_id"],
            organization=self.request.user.organization,
        )

    def get_queryset(self):
        return Material.objects.filter(product=self.get_product())

    def perform_create(self, serializer):
        serializer.save(product=self.get_product())


class MaterialDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, IsAdminOrEditor]
    serializer_class = MaterialSerializer

    def get_queryset(self):
        return Material.objects.filter(
            product_id=self.kwargs["product_id"],
            product__organization=self.request.user.organization,
        )


class CertificationListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsAdminOrEditor]
    serializer_class = CertificationSerializer

    def get_product(self):
        return get_object_or_404(
            Product,
            pk=self.kwargs["product_id"],
            organization=self.request.user.organization,
        )

    def get_queryset(self):
        return Certification.objects.filter(product=self.get_product())

    def perform_create(self, serializer):
        serializer.save(product=self.get_product())


class CertificationDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, IsAdminOrEditor]
    serializer_class = CertificationSerializer

    def get_queryset(self):
        return Certification.objects.filter(
            product_id=self.kwargs["product_id"],
            product__organization=self.request.user.organization,
        )


@extend_schema_view(
    post=extend_schema(
        request={
            "multipart/form-data": {
                "type": "object",
                "properties": {
                    "file": {"type": "string", "format": "binary"},
                    "file_type": {"type": "string", "enum": ["file", "image"]},
                },
                "required": ["file", "file_type"],
            }
        },
        responses={201: ProductDocumentSerializer},
    )
)
class DocumentListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsAdminOrEditor]
    serializer_class = ProductDocumentSerializer
    parser_classes = [MultiPartParser, FormParser]

    def get_product(self):
        return get_object_or_404(
            Product,
            pk=self.kwargs["product_id"],
            organization=self.request.user.organization,
        )

    def get_queryset(self):
        return ProductDocument.objects.filter(
            product=self.get_product(),
            organization=self.request.user.organization,
        )

    def perform_create(self, serializer):
        uploaded = serializer.validated_data["file"]
        serializer.save(
            product=self.get_product(),
            organization=self.request.user.organization,
            original_name=uploaded.name,
            size=uploaded.size,
            uploaded_by=self.request.user,
        )


class DocumentDetailView(generics.RetrieveDestroyAPIView):
    permission_classes = [IsAuthenticated, IsAdminOrEditor]
    serializer_class = ProductDocumentSerializer

    def get_queryset(self):
        return ProductDocument.objects.filter(
            product_id=self.kwargs["product_id"],
            organization=self.request.user.organization,
        )


class PassportDetailView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = ProductSerializer
    lookup_field = "public_id"

    def get_queryset(self):
        return Product.objects.filter(status=Product.Status.PUBLISHED)


class PassportScanView(generics.GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = ScanSerializer

    def post(self, request, public_id):
        product = get_object_or_404(
            Product,
            public_id=public_id,
            status=Product.Status.PUBLISHED,
        )
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        scan = ScanEvent.objects.create(
            product=product,
            organization=product.organization,
            user_agent=serializer.validated_data.get(
                "user_agent", request.META.get("HTTP_USER_AGENT", "")
            ),
        )
        return Response(
            {"id": scan.id, "scanned_at": scan.scanned_at},
            status=status.HTTP_201_CREATED,
        )


class AnalyticsView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated, IsAdminOrEditor]
    serializer_class = ProductSerializer

    def get(self, request):
        org = request.user.organization
        products = Product.objects.filter(organization=org).exclude(
            status=Product.Status.ARCHIVED
        )
        scans = ScanEvent.objects.filter(organization=org)
        return Response(
            {
                "total_products": products.count(),
                "published_count": products.filter(status=Product.Status.PUBLISHED).count(),
                "unpublished_count": products.exclude(status=Product.Status.PUBLISHED).count(),
                "total_scans": scans.count(),
                "scans_by_product": list(
                    scans.values("product_id", "product__name")
                    .annotate(count=Count("id"))
                    .order_by("-count")
                ),
                "scans_over_time": list(
                    scans.annotate(day=TruncDate("scanned_at"))
                    .values("day")
                    .annotate(count=Count("id"))
                    .order_by("day")
                ),
            }
        )
