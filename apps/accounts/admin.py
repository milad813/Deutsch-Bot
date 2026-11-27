from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import ConsentRecord, User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = ("username", "display_name", "role", "timezone", "is_active", "created_at")
    list_filter = ("role", "is_active") + DjangoUserAdmin.list_filter
    fieldsets = DjangoUserAdmin.fieldsets + (
        ("محصول", {"fields": ("display_name", "role", "timezone", "ui_language")}),
    )


@admin.register(ConsentRecord)
class ConsentRecordAdmin(admin.ModelAdmin):
    list_display = ("user", "kind", "granted", "created_at", "revoked_at")
    list_filter = ("kind", "granted")
    search_fields = ("user__username",)
