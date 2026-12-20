from django.contrib import admin

from .models import Game, Move


@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "mode",
        "status",
        "result",
        "termination",
        "room_code",
        "white_player",
        "black_player",
        "move_count",
        "created_at",
    )
    list_filter = ("mode", "status", "result", "time_control_category")
    search_fields = ("id", "room_code", "white_player__username", "black_player__username")


@admin.register(Move)
class MoveAdmin(admin.ModelAdmin):
    list_display = ("id", "game", "move_number", "color", "notation", "uci", "created_at")
    list_filter = ("color",)
    search_fields = ("game__id", "notation", "uci")
