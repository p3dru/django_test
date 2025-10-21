import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()

@pytest.mark.django_db
def test_signup_creates_user(client):
    response = client.post(
        reverse("accounts:signup"),
        {"username": "teste", "email": "teste@mail.com", "password1": "senhaSegura123", "password2": "senhaSegura123"},
        follow=True
    )
    assert response.status_code == 200
    assert User.objects.filter(username="teste").exists()
