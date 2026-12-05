import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from apps.accounts.models import Organization, User
from apps.products.models import Product, ScanEvent


@pytest.fixture
def api():
    return APIClient()


def make_org_admin(email="admin@a.com", password="password123", org_name="Org A"):
    org = Organization.objects.create(name=org_name)
    user = User.objects.create_user(
        email=email,
        password=password,
        organization=org,
        role=User.Role.ADMIN,
    )
    return org, user


def make_editor(org, email="editor@a.com", password="password123"):
    return User.objects.create_user(
        email=email,
        password=password,
        organization=org,
        role=User.Role.EDITOR,
    )


def auth(client, email, password="password123"):
    response = client.post(
        reverse("auth-login"),
        {"email": email, "password": password},
        format="json",
    )
    assert response.status_code == 200
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
    return response


@pytest.mark.django_db
def test_login(api):
    make_org_admin()
    response = api.post(
        reverse("auth-login"),
        {"email": "admin@a.com", "password": "password123"},
        format="json",
    )
    assert response.status_code == 200
    assert "access" in response.data
    assert "refresh" in response.data


@pytest.mark.django_db
def test_editor_publish_returns_403(api):
    org, _ = make_org_admin()
    editor = make_editor(org)
    product = Product.objects.create(
        organization=org,
        name="Shoe",
        status=Product.Status.READY,
        created_by=editor,
    )
    auth(api, "editor@a.com")
    response = api.post(reverse("product-publish", kwargs={"pk": product.pk}))
    assert response.status_code == 403
    product.refresh_from_db()
    assert product.status == Product.Status.READY


@pytest.mark.django_db
def test_admin_publish_works(api):
    org, admin = make_org_admin()
    product = Product.objects.create(
        organization=org,
        name="Shoe",
        status=Product.Status.READY,
        created_by=admin,
    )
    auth(api, "admin@a.com")
    response = api.post(reverse("product-publish", kwargs={"pk": product.pk}))
    assert response.status_code == 200
    product.refresh_from_db()
    assert product.status == Product.Status.PUBLISHED
    assert product.public_id is not None
    assert product.published_at is not None


@pytest.mark.django_db
def test_org_isolation(api):
    org_a, admin_a = make_org_admin(email="admin@a.com", org_name="Org A")
    org_b, _ = make_org_admin(email="admin@b.com", org_name="Org B")
    product_b = Product.objects.create(
        organization=org_b,
        name="Secret",
        created_by=admin_a,
    )
    auth(api, "admin@a.com")
    response = api.get(reverse("product-detail", kwargs={"pk": product_b.pk}))
    assert response.status_code == 404


@pytest.mark.django_db
def test_public_passport_only_published(api):
    org, admin = make_org_admin()
    draft = Product.objects.create(
        organization=org,
        name="Draft",
        status=Product.Status.DRAFT,
        public_id="11111111-1111-1111-1111-111111111111",
        created_by=admin,
    )
    published = Product.objects.create(
        organization=org,
        name="Live",
        status=Product.Status.PUBLISHED,
        public_id="22222222-2222-2222-2222-222222222222",
        created_by=admin,
    )
    draft_response = api.get(
        reverse("passport-detail", kwargs={"public_id": draft.public_id})
    )
    live_response = api.get(
        reverse("passport-detail", kwargs={"public_id": published.public_id})
    )
    assert draft_response.status_code == 404
    assert live_response.status_code == 200
    assert live_response.data["name"] == "Live"


@pytest.mark.django_db
def test_scan_creates_event(api):
    org, admin = make_org_admin()
    product = Product.objects.create(
        organization=org,
        name="Live",
        status=Product.Status.PUBLISHED,
        public_id="33333333-3333-3333-3333-333333333333",
        created_by=admin,
    )
    response = api.post(
        reverse("passport-scan", kwargs={"public_id": product.public_id}),
        {"user_agent": "test-agent"},
        format="json",
    )
    assert response.status_code == 201
    assert ScanEvent.objects.filter(product=product, organization=org).count() == 1
