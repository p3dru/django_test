from celery import shared_task
import pandas as pd, os
from .models import Dataset

@shared_task(bind=True)
def process_dataset_task(self, dataset_id):
    try:
        dataset = Dataset.objects.get(pk=dataset_id)
        dataset.status = "PROCESSING"
        dataset.save(update_fields=["status"])

        file_path = dataset.file.path
        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".csv":
            df = pd.read_csv(file_path, nrows=5)
        elif ext in [".xls", ".xlsx"]:
            df = pd.read_excel(file_path, nrows=5)
        else:
            dataset.status = "ERROR"
            dataset.notes = "Formato não suportado."
            dataset.save(update_fields=["status", "notes"])
            return
    
        cols = ", ".join(df.columns[:5])
        dataset.notes = f"Prévia automática (async): {len(df)} linhas, colunas: {cols}"
        dataset.status = "DONE"
        dataset.save(update_fields=["status", "notes"])
    except Exception as e:
        dataset.status = "ERROR"
        dataset.notes = f"Erro Celery: {e}"
        dataset.save(update_fields=["status", "notes"])