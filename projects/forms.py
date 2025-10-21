from django import forms
from .models import Dataset

class DatasetForm(forms.ModelForm):
    class Meta:
        model = Dataset
        fields = [ "file", "original_name", "notes"]

    
    def clean_file(self):
        file = self.cleaned_data["file"]

        if file.size > 20 * 1024 * 1024:
            raise forms.ValidationError("O arquivo não pode exceder 20 MB.")
        
        valid_exts = [".csv", ".xlsx", ".xls"]
        if not any(file.name.lower().endswith(ext) for ext in valid_exts):
            raise forms.ValidationError("Apenas arquivos CSV e Excel são permitidos.")
        
        return file