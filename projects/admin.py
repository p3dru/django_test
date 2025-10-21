from django.contrib import admin
from .models import Project, Dataset

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "created_at")
    search_fields = ("name", "owner__username")

@admin.register(Dataset)
class DatasetAdmin(admin.ModelAdmin):
    list_display = ("original_name", "project", "uploaded_at")
    search_fields = ("original_name", "project__name")
    list_filter = ("uploaded_at",)
