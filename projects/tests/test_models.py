import pytest
from projects.models import Project, Dataset
from django.contrib.auth.models import User

@pytest.mark.django_db
def test_project_creation():
    user = User.objects.create_user("exemplo", "1234")
    project = Project.objects.create(name="Exemplo de teste", description="Proj test", owner=user)
    assert project.name == "Exemplo de teste"
    assert project.owner == user
    assert str(project) == "Exemplo de teste"

@pytest.mark.django_db
def test_dataset_creation(tmp_path):
    user = User.objects.create_user(username="pedro", password="1234")
    project = Project.objects.create(name="Proj", owner=user)
    file = tmp_path / "dados.csv"
    file.write_text("col1,col2\n1,2\n")
    dataset = Dataset.objects.create(
        project=project,
        file=file.name,
        original_name="dados.csv"
    )
    assert dataset.project == project