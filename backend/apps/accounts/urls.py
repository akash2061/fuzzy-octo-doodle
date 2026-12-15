from django.urls import path

from .views import (
    ChangePasswordView,
    HealthCheckView,
    LoginView,
    LogoutView,
    MeProfileView,
    RegisterView,
)

urlpatterns = [
    path("health", HealthCheckView.as_view(), name="health-check"),
    path("auth/register", RegisterView.as_view(), name="auth-register"),
    path("auth/login", LoginView.as_view(), name="auth-login"),
    path("auth/logout", LogoutView.as_view(), name="auth-logout"),
    path("auth/change-password", ChangePasswordView.as_view(), name="auth-change-password"),
    path("users/me", MeProfileView.as_view(), name="users-me"),
]
