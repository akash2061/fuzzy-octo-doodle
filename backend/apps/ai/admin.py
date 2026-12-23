from django.contrib import admin

from .models import AIGame


@admin.register(AIGame)
class AIGameAdmin(admin.ModelAdmin):
    list_display = ("id", "game", "difficulty", "player_color", "engine_name", "created_at")
    list_filter = ("difficulty", "engine_name", "player_color")
