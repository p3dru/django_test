from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.core.cache import cache

from .models import Dataset
from .tasks import process_dataset_task

import os
import pandas as pd

def _report_keys_for(instance):
    # geramos possíveis chaves antigas/novas — por simplicidade, apagamos a prefix
    # (se usar django-redis, dá para usar delete_pattern; aqui vamos tentar a chave atual)
    try:
        size = os.path.getsize(instance.file.path)
    except Exception:
        size = 0
    ts = int(instance.uploaded_at.timestamp()) if instance.uploaded_at else 0
    return [f"report:{instance.pk}:{size}:{ts}"]

@receiver(post_save, sender=Dataset)
def invalidate_report_cache_on_save(sender, instance, **kwargs):
    for k in _report_keys_for(instance):
        cache.delete(k)

@receiver(post_delete, sender=Dataset)
def invalidate_report_cache_on_delete(sender, instance, **kwargs):
    for k in _report_keys_for(instance):
        cache.delete(k)


@receiver(post_save, sender=Dataset)
def process_dataset_after_upload(sender, instance, created, **kwargs):
    """
    Roda automaticamente sempre que um novo Dataset é salvo
    """

    if not created:
        return


    file_path = instance.file.path
    ext = os.path.splitext(file_path)[1].lower()

    try:
        if ext == ".csv":
            df = pd.read_csv(file_path, nrows=5)
        elif ext in [".xls", ".xlsx"]:
            df = pd.read_excel(file_path, nrows=5)
        else:
            return
    
        # grava metadados simples no campo notes
        cols = ", ".join(df.columns[:5])
        instance.notes = f"Prévia automática: {len(df)} linhas, colunas: {cols}"
        instance.save(update_fields=["notes"])

    except Exception as e:
        instance.notes = f"Falha no pré-processamento: {e}"
        instance.save(update_fields=["notes"])  

@receiver(post_save, sender=Dataset)
def enqueue_processsing(sender, instance, created, **kwargs):
    if created:
        process_dataset_task.delay(instance.id)