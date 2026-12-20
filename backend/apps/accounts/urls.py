from django.urls import path

from config.constants import API_ROUTES, URL_NAMES

from .views import (
    ChangePasswordView,
    HealthCheckView,
    LoginView,
    LogoutView,
    MeProfileView,
    RegisterView,
)

urlpatterns = [
    path(API_ROUTES["HEALTH"], HealthCheckView.as_view(), name=URL_NAMES["HEALTH"]),
    path(API_ROUTES["AUTH_REGISTER"], RegisterView.as_view(), name=URL_NAMES["AUTH_REGISTER"]),
    path(API_ROUTES["AUTH_LOGIN"], LoginView.as_view(), name=URL_NAMES["AUTH_LOGIN"]),
    path(API_ROUTES["AUTH_LOGOUT"], LogoutView.as_view(), name=URL_NAMES["AUTH_LOGOUT"]),
    path(
        API_ROUTES["AUTH_CHANGE_PASSWORD"],
        ChangePasswordView.as_view(),
        name=URL_NAMES["AUTH_CHANGE_PASSWORD"],
    ),
    path(API_ROUTES["USERS_ME"], MeProfileView.as_view(), name=URL_NAMES["USERS_ME"]),
]
