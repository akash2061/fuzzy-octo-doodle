from django.contrib import admin

from .models import Puzzle, PuzzleAttempt


@admin.register(Puzzle)
class PuzzleAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "difficulty", "theme", "puzzle_date")
    list_filter = ("difficulty", "theme")


@admin.register(PuzzleAttempt)
class PuzzleAttemptAdmin(admin.ModelAdmin):
    list_display = ("id", "puzzle", "player", "is_correct", "attempted_at")
    list_filter = ("is_correct",)
