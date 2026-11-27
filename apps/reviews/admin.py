from django.contrib import admin

from .models import ReviewCard, ReviewEvent


@admin.register(ReviewCard)
class ReviewCardAdmin(admin.ModelAdmin):
    list_display = ("user", "target_type", "target_id", "direction", "state", "due_at", "algorithm_version")
    list_filter = ("direction", "state", "algorithm_version")


@admin.register(ReviewEvent)
class ReviewEventAdmin(admin.ModelAdmin):
    list_display = ("card", "result", "reviewed_at", "due_before", "due_after")
    list_filter = ("result",)
