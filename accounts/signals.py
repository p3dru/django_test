# accounts/signals.py
from django.db.models.signals import post_migrate
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.dispatch import receiver
from projects.models import Project

@receiver(post_migrate)
def ensure_groups(sender, **kwargs):
    # cria/garante grupo
    gestores, _ = Group.objects.get_or_create(name="Gestores")
    # dá permissão de adicionar Project
    ct = ContentType.objects.get_for_model(Project)
    add_project, _= Permission.objects.get_or_create(
        codename = "add_project",
        content_type = ct,
        defaults = {"name": "Can add project"},
    )
    gestores.permissions.add(add_project)
