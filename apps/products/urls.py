from django.urls import path

from .views import (
    AnalyticsView,
    CertificationDetailView,
    CertificationListCreateView,
    DocumentDetailView,
    DocumentListCreateView,
    MaterialDetailView,
    MaterialListCreateView,
    PassportDetailView,
    PassportScanView,
    ProductDetailView,
    ProductListCreateView,
    ProductPublishView,
)

urlpatterns = [
    path("products/", ProductListCreateView.as_view(), name="product-list-create"),
    path("products/<int:pk>/", ProductDetailView.as_view(), name="product-detail"),
    path(
        "products/<int:pk>/publish/",
        ProductPublishView.as_view(),
        name="product-publish",
    ),
    path(
        "products/<int:product_id>/materials/",
        MaterialListCreateView.as_view(),
        name="material-list-create",
    ),
    path(
        "products/<int:product_id>/materials/<int:pk>/",
        MaterialDetailView.as_view(),
        name="material-detail",
    ),
    path(
        "products/<int:product_id>/certifications/",
        CertificationListCreateView.as_view(),
        name="certification-list-create",
    ),
    path(
        "products/<int:product_id>/certifications/<int:pk>/",
        CertificationDetailView.as_view(),
        name="certification-detail",
    ),
    path(
        "products/<int:product_id>/documents/",
        DocumentListCreateView.as_view(),
        name="document-list-create",
    ),
    path(
        "products/<int:product_id>/documents/<int:pk>/",
        DocumentDetailView.as_view(),
        name="document-detail",
    ),
    path(
        "passport/<uuid:public_id>/",
        PassportDetailView.as_view(),
        name="passport-detail",
    ),
    path(
        "passport/<uuid:public_id>/scan/",
        PassportScanView.as_view(),
        name="passport-scan",
    ),
    path("analytics/", AnalyticsView.as_view(), name="analytics"),
]
