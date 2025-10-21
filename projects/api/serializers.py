from rest_framework import serializers
from projects.models import Project, Dataset

class DatasetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dataset
        fields = ["id", "original_name", "uploaded_at", "status", "notes", "file"]
    
class ProjectSerializer(serializers.ModelSerializer):
    datasets = DatasetSerializer(many=True, read_only=True)

    class Meta:
        model = Project
        fields = ["id", "name", "description", "created_at", "datasets"]