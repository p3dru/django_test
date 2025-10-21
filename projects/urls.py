from django.urls import path
from .views import (
    ProjectListView, ProjectDetailView,
    ProjectCreateView, DatasetUploadView,
    DatasetDeleteView, dataset_report
)

app_name = "projects"

urlpatterns = [
    path("", ProjectListView.as_view(), name="project_list"),
    path("novo/", ProjectCreateView.as_view(), name="project_create"),
    path("<int:pk>/", ProjectDetailView.as_view(), name="project_detail"),
    path("<int:project_id>/upload/", DatasetUploadView.as_view(), name="dataset_upload"),
    path("dataset/<int:pk>/delete", DatasetDeleteView.as_view(), name="dataset_delete"),
    path("dataset/<int:pk>/report/", dataset_report, name="dataset_report"),
]
