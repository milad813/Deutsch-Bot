from django.contrib import admin

from .models import ErrorCluster, ErrorInstance


@admin.register(ErrorCluster)
class ErrorClusterAdmin(admin.ModelAdmin):
    list_display = ("user", "error_type", "skill", "title_fa")
    search_fields = ("user__username",)


@admin.register(ErrorInstance)
class ErrorInstanceAdmin(admin.ModelAdmin):
    list_display = ("user", "error_type", "skill", "status", "times_seen", "last_seen_at")
    list_filter = ("status", "error_type", "skill", "help_type")
    search_fields = ("user__username", "source_key")
    # Derived data: admins can read the notebook but not edit the facts.
    readonly_fields = [
        f.name for f in ErrorInstance._meta.get_fields() if hasattr(f, "attname")
    ]

    def has_add_permission(self, request) -> bool:
        return False

    def has_change_permission(self, request, obj=None) -> bool:
        return False
