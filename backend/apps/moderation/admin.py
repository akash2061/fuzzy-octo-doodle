from django.contrib import admin

from .models import Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ("id", "reporter", "reported_user", "status", "created_at", "reviewed_by")
    list_filter = ("status",)
    search_fields = ("reporter__username", "reported_user__username", "reason")
