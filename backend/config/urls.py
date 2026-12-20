from django.contrib import admin
from django.urls import include, path

from .constants import ADMIN_PREFIX, API_PREFIX

urlpatterns = [
    path(ADMIN_PREFIX, admin.site.urls),
    path(API_PREFIX, include("apps.accounts.urls")),
    path(API_PREFIX, include("apps.moderation.urls")),
    path(API_PREFIX, include("apps.games.urls")),
]
