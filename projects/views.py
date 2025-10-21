from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, DeleteView
from django.core.cache import cache
from django.conf import settings

from .models import Project, Dataset
from .forms import DatasetForm

import pandas as pd
import os

class ProjectListView(LoginRequiredMixin, ListView):
    model = Project
    paginate_by = 10
    template_name = "projects/project_list.html"

    def get_queryset(self):
        return Project.objects.filter(owner=self.request.user)


class ProjectDetailView(LoginRequiredMixin, DetailView):
    model = Project
    template_name = "projects/project_detail.html"

    def get_queryset(self):
        return Project.objects.filter(owner=self.request.user)


class ProjectCreateView(PermissionRequiredMixin, LoginRequiredMixin, CreateView):
    permission_required = "projects.add_project"
    # apenas mostra na tela
    #raise_exception = True 
    raise_exception = False
    model = Project
    fields = ["name", "description"]
    template_name = "projects/project_form.html"
    success_url = reverse_lazy("projects:project_list")

    def handle_no_permission(self):
        from django.contrib import messages
        from django.shortcuts import redirect
        messages.error(self.request, "Você não tem permissão para criar projetos.")
        return redirect("projects:project_list")

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class DatasetUploadView(LoginRequiredMixin, CreateView):
    model = Dataset
    form_class = DatasetForm
    template_name = "projects/dataset_form.html"

    # 1) GARANTA que isto retorna UM objeto (nunca lista)
    def dispatch(self, request, *args, **kwargs):
        project_id = kwargs.get("project_id")
        self.project = get_object_or_404(Project, pk=project_id, owner=request.user)
        return super().dispatch(request, *args, **kwargs)

    # 2) Envie o projeto ao template SEMPRE
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["project"] = self.project
        ctx["project_id"] = self.project.pk
        return ctx

    # 3) Salve ligando ao projeto
    def form_valid(self, form):
        form.instance.project = self.project
        form.instance.original_name = form.cleaned_data["file"].name
        form.save()
        messages.success(self.request, "Arquivo enviado com sucesso!")
        return redirect("projects:project_detail", pk=self.project.pk)

    def form_invalid(self, form):
        messages.error(self.request, "Erro ao enviar arquivo. Verifique o formato e tente novamente.")
        return self.render_to_response(self.get_context_data(form=form))

class DatasetDeleteView(LoginRequiredMixin, DeleteView):
    model = Dataset
    template_name = "projects/dataset_confirm_delete.html"

    def get_queryset(self):
        # só permite excluir datasets do próprio usuário
        return Dataset.objects.filter(project__owner=self.request.user)
    
    def get_success_url(self):
        return self.object.project.get_absolute_url()


def _report_cache_key(dataset):
    # Invalida quando arquivo muda (tamanho) ou quando o dataset é refeito (uploaded_at)
    size = os.path.getsize(dataset.file.path)
    ts = int(dataset.uploaded_at.timestamp())
    return f"report:{dataset.pk}:{size}:{ts}"

def dataset_report(request, pk):
    dataset = Dataset.objects.get(pk=pk, project__owner=request.user)

    cache_key = _report_cache_key(dataset)
    cached = cache.get(cache_key)
    if cached:
        return render(request, "projects/dataset_report.html", {"dataset": dataset, **cached})

    file_path = dataset.file.path
    ext = os.path.splitext(file_path)[1].lower()

    try:
        if ext == ".csv":
            df = pd.read_csv(file_path)
        elif ext in [".xls", ".xlsx"]:
            df = pd.read_excel(file_path)
        else:
            ctx = {"error": "Formato não suportado."}
            return render(request, "projects/dataset_report.html", {"dataset": dataset, **ctx})

        preview_html = df.head(20).to_html(classes="table table-striped", index=False)
        stats_html = df.describe(include="all").to_html(classes="table table-bordered", index=True)

        ctx = {"preview_html": preview_html, "stats_html": stats_html}
        cache.set(cache_key, ctx, getattr(settings, "CACHE_TTL", 300))  # default 5min
        return render(request, "projects/dataset_report.html", {"dataset": dataset, **ctx})

    except Exception as e:
        return render(request, "projects/dataset_report.html", {"dataset": dataset, "error": str(e)})