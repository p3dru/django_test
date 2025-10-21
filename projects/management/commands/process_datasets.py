from django.core.management.base import BaseCommand
from projects.models import Dataset
from projects.signals import process_dataset_after_upload

class Command(BaseCommand):
    help = "Reprocessa todos os datasets existentes (por exemplo, após atualização do parser)."

    def handle(self, *args, **options):
        for dataset in Dataset.objects.all():
            self.stdout.write(f"Processando {dataset.original_name}...")
            process_dataset_after_upload(Dataset, dataset, created=True)
        self.stdout.write(self.style.SUCCESS("Reprocessamento concluído."))
