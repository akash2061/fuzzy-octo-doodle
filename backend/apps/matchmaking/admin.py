from django.contrib import admin

from .models import MatchmakingQueueEntry


@admin.register(MatchmakingQueueEntry)
class MatchmakingQueueEntryAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "rating_snapshot",
        "time_control_category",
        "initial_seconds",
        "increment_seconds",
        "status",
        "matched_game",
        "enqueued_at",
    )
    list_filter = ("status", "time_control_category")
    search_fields = ("user__username",)
