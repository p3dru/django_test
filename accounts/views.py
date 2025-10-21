# accounts/views.py
from django.contrib import messages
from django.contrib.auth import login
from django.urls import reverse_lazy
from django.views.generic import FormView
from .forms import SignupForm

class SignupView(FormView):
    template_name = "accounts/signup.html"
    form_class = SignupForm
    success_url = reverse_lazy("projects:project_list")

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)  # já entra logado
        messages.success(self.request, "Conta criada! Bem-vindo(a).")
        return super().form_valid(form)
