# accounts/urls.py
from django.urls import path, reverse_lazy
from django.contrib.auth import views as auth_views
from .views import SignupView

app_name = "accounts"

urlpatterns = [
    # auth básico
    path("login/",  auth_views.LoginView.as_view(template_name="accounts/login.html"),  name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    # signup
    path("signup/", SignupView.as_view(), name="signup"),

    # troca de senha (logado)
    path("password_change/",
         auth_views.PasswordChangeView.as_view(template_name="accounts/password_change_form.html"),
         name="password_change"),
    path("password_change/done/",
         auth_views.PasswordChangeDoneView.as_view(template_name="accounts/password_change_done.html"),
         name="password_change_done"),

    # reset de senha (via e-mail)
    path(
    "password_reset/",
    auth_views.PasswordResetView.as_view(
        template_name="accounts/password_reset_form.html",
        success_url=reverse_lazy("accounts:password_reset_done"),
        # 👇 isso é o que corrige o erro:
        extra_email_context={"password_reset_confirm_url_name": "accounts:password_reset_confirm"},
    ),
    name="password_reset",
),

    path("password_reset/done/",
         auth_views.PasswordResetDoneView.as_view(template_name="accounts/password_reset_done.html"),
         name="password_reset_done"),
    path("reset/<uidb64>/<token>/",
         auth_views.PasswordResetConfirmView.as_view(template_name="accounts/password_reset_confirm.html"),
         name="password_reset_confirm"),
    path("reset/done/",
         auth_views.PasswordResetCompleteView.as_view(template_name="accounts/password_reset_complete.html"),
         name="password_reset_complete"),
]
