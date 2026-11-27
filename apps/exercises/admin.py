from django.contrib import admin

from .models import AnswerPolicy, Exercise, ExerciseRevision, Hint, LessonExercise, RevisionOption, Rubric


class RevisionOptionInline(admin.TabularInline):
    model = RevisionOption
    extra = 0


class HintInline(admin.TabularInline):
    model = Hint
    extra = 0


@admin.register(ExerciseRevision)
class ExerciseRevisionAdmin(admin.ModelAdmin):
    list_display = ("exercise", "revision_number", "is_published", "is_suspended")
    list_filter = ("is_published", "is_suspended")
    search_fields = ("instructions_fa",)  # prompt is JSONField — not searchable on Postgres
    inlines = [RevisionOptionInline, HintInline]

    def has_change_permission(self, request, obj=None):
        # Published revisions are immutable (spec 21.1): fixes create a new revision.
        if obj is not None and obj.is_published:
            return False
        return super().has_change_permission(request, obj)


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ("kind", "skill", "status", "author", "updated_at")
    list_filter = ("kind", "skill", "status")


@admin.register(AnswerPolicy)
class AnswerPolicyAdmin(admin.ModelAdmin):
    list_display = ("id", "schema_version", "version", "created_at")


@admin.register(LessonExercise)
class LessonExerciseAdmin(admin.ModelAdmin):
    list_display = ("lesson", "exercise", "order")


admin.site.register(Rubric)
