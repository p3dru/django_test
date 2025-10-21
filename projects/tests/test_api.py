# projects/tests/test_api.py
import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from projects.models import Project

User = get_user_model()

@pytest.mark.django_db
def test_projects_list_with_force_authenticate():
    u = User.objects.create_user(username="joao", password="senha123")
    Project.objects.create(name="Proj A", owner=u)

    c = APIClient()
    c.force_authenticate(user=u)  # <<-- autentica sem JWT
    r = c.get("/api/v1/projects/")
    assert r.status_code == 200
    body = r.json()
    results = body.get("results", body)
    names = [p["name"] for p in results]
    assert "Proj A" in names


@pytest.mark.django_db
def test_jwt_obtain_and_list_projects():
    u = User.objects.create_user(username="joao", password="senha123")
    Project.objects.create(name="Proj A", owner=u)

    c = APIClient()
    # obter tokens
    resp = c.post(reverse("token_obtain_pair"), {"username": "joao", "password": "senha123"}, format="json")
    assert resp.status_code == 200, resp.content
    access = resp.data["access"]

    # usar JWT
    c.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    r = c.get("/api/v1/projects/")
    assert r.status_code == 200, r.content
    body = r.json()
    results = body.get("results", body)
    names = [p["name"] for p in results]
    assert "Proj A" in names


@pytest.mark.django_db
def test_projects_isolated_per_user():
    u1 = User.objects.create_user(username="u1", password="x")
    u2 = User.objects.create_user(username="u2", password="x")
    Project.objects.create(name="P1", owner=u1)
    Project.objects.create(name="P2", owner=u2)

    c = APIClient()
    # autentica u1 com force_authenticate (mais direto e estável)
    c.force_authenticate(user=u1)
    r = c.get("/api/v1/projects/")
    assert r.status_code == 200, r.content
    body = r.json()
    results = body.get("results", body)
    assert len(results) == 1 and results[0]["name"] == "P1"
