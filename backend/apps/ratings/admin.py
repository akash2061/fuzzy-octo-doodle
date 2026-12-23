from django.contrib import admin

from .models import RatingHistory


@admin.register(RatingHistory)
class RatingHistoryAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "game",
        "player",
        "opponent",
        "old_rating",
        "new_rating",
        "rating_delta",
        "outcome",
        "created_at",
    )
    list_filter = ("outcome",)
    search_fields = ("player__username", "opponent__username", "game__id")
