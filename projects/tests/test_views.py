import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from projects.models import Project

User = get_user_model()

@pytest.mark.django_db
def test_redirect_if_not_logged(client):
    response = client.get(reverse("projects:project_list"))
    assert response.status_code == 302  # redirect to login

@pytest.mark.django_db
def test_project_list_logged(client):
    user = User.objects.create_user(username="joao", password="123")
    client.login(username="joao", password="123")
    Project.objects.create(name="P1", owner=user)
    response = client.get(reverse("projects:project_list"))
    assert response.status_code == 200
    assert b"P1" in response.content
