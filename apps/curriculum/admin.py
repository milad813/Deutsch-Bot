from django.contrib import admin

from .models import Course, LearningObjective, Lesson, LessonObjective, Prerequisite, Unit


class LessonObjectiveInline(admin.TabularInline):
    model = LessonObjective
    extra = 0


class PrerequisiteInline(admin.TabularInline):
    model = Prerequisite
    fk_name = "lesson"
    extra = 0


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title_fa", "level", "status", "updated_at")
    list_filter = ("level", "status")
    search_fields = ("title_fa", "slug")


class LessonInline(admin.StackedInline):
    model = Lesson
    extra = 0
    show_change_link = True


@admin.register(Unit)
class UnitAdmin(admin.ModelAdmin):
    list_display = ("title_fa", "course", "order")
    inlines = [LessonInline]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("title_fa", "title_de", "level", "status", "version", "estimated_minutes")
    list_filter = ("level", "status")
    search_fields = ("title_fa", "title_de", "slug")
    inlines = [LessonObjectiveInline, PrerequisiteInline]


@admin.register(LearningObjective)
class LearningObjectiveAdmin(admin.ModelAdmin):
    list_display = ("code", "description_fa")
    search_fields = ("code", "description_fa")
