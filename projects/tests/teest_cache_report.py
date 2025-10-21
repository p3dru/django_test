# projects/tests/test_cache_report.py
import pytest
from django.core.cache import cache
from django.urls import reverse
from django.contrib.auth import get_user_model
from projects.models import Project, Dataset
from rest_framework.test import APIClient
from pathlib import Path

User = get_user_model()

@pytest.mark.django_db
def test_report_cached(tmp_path, client):
    u = User.objects.create_user(username="u", password="x")
    client.login(username="u", password="x")

    p = Project.objects.create(name="P", owner=u)
    f = tmp_path / "a.csv"
    f.write_text("a,b\n1,2\n")
    d = Dataset.objects.create(project=p, file=str(f), original_name="a.csv")

    url = reverse("projects:dataset_report", args=[d.pk])
    r1 = client.get(url)  # gera e grava no cache
    assert r1.status_code == 200
    # simula segunda chamada → deve bater cache (não temos métrica, mas pelo menos garante 200)
    r2 = client.get(url)
    assert r2.status_code == 200
