from django.contrib import admin

from .models import GrammarNote


@admin.register(GrammarNote)
class GrammarNoteAdmin(admin.ModelAdmin):
    list_display = ("title_fa", "slug", "topic_key", "lesson", "level", "status", "order")
    list_filter = ("status", "level")
    search_fields = ("title_fa", "slug", "topic_key", "summary_fa", "body_fa")
    ordering = ("order", "title_fa")
