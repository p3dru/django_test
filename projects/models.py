# projects/models.py
from django.conf import settings
from django.db import models
from django.urls import reverse

class Project(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="projects"
    )
    name = models.CharField("Nome do projeto", max_length=120)
    description = models.TextField("Descrição", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse("projects:project_detail", kwargs={"pk": self.pk})


def upload_to_dataset(instance, filename):
    return f"datasets/project_{instance.project_id}/{filename}"

class Dataset(models.Model):
    STATUS_CHOICES = [
        ("PENDING", "Pendente"),
        ("PROCESSING", "Processando"),
        ("DONE", "Concluído"),
        ("ERROR", "Erro"),
    ]
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="datasets")
    file = models.FileField("Arquivo", upload_to=upload_to_dataset)
    original_name = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField("Notas", blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING")

    def __str__(self):
        return f"{self.original_name} ({self.project.name})"
