from django.contrib import admin

from .models import ActivityEvent, Attempt, AttemptEvaluation, LearningSession, SessionActivity


class SessionActivityInline(admin.TabularInline):
    model = SessionActivity
    extra = 0
    can_delete = False
    fields = ("order", "kind", "state", "result")
    readonly_fields = fields


@admin.register(LearningSession)
class LearningSessionAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "mode", "state", "state_version", "created_at", "completed_at")
    list_filter = ("mode", "state")
    inlines = [SessionActivityInline]


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "session", "activity", "idempotency_key", "received_at")
    search_fields = ("idempotency_key",)


@admin.register(AttemptEvaluation)
class AttemptEvaluationAdmin(admin.ModelAdmin):
    list_display = ("attempt", "result", "evaluator", "policy_version", "evaluated_at")
    list_filter = ("result", "evaluator")

    # Evaluations are immutable (spec 21.1)
    def has_change_permission(self, request, obj=None):
        return False

    def has_add_permission(self, request):
        return False


@admin.register(ActivityEvent)
class ActivityEventAdmin(admin.ModelAdmin):
    list_display = ("user", "event_type", "kind", "created_at")
    list_filter = ("event_type", "kind")
