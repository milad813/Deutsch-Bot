from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import ConsentRecord, PushSubscription, ReminderDelivery, User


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


@admin.register(PushSubscription)
class PushSubscriptionAdmin(admin.ModelAdmin):
    list_display = ("user", "endpoint", "failure_count", "created_at", "revoked_at")
    search_fields = ("user__username", "endpoint")


@admin.register(ReminderDelivery)
class ReminderDeliveryAdmin(admin.ModelAdmin):
    list_display = ("user", "local_date", "channel", "status", "sent_at")
    list_filter = ("channel", "status")
