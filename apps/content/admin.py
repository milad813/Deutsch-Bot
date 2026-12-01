from django.contrib import admin

from .models import (
    Example,
    Lexeme,
    LessonVocabulary,
    MediaAsset,
    Phrase,
    ReadingPassage,
    Sense,
    VocabularyBook,
    VocabularyChapter,
    VocabularyEntry,
    WordForm,
)


class SenseInline(admin.TabularInline):
    model = Sense
    extra = 0


class ExampleInline(admin.TabularInline):
    model = Example
    extra = 0


class WordFormInline(admin.TabularInline):
    model = WordForm
    extra = 0


@admin.register(Lexeme)
class LexemeAdmin(admin.ModelAdmin):
    list_display = ("base_form", "part_of_speech", "article", "plural_form", "level", "status")
    list_filter = ("part_of_speech", "article", "level", "status")
    search_fields = ("base_form",)
    inlines = [SenseInline, WordFormInline]


@admin.register(Sense)
class SenseAdmin(admin.ModelAdmin):
    list_display = ("lexeme", "meaning_fa", "register", "topic", "status")
    list_filter = ("register", "status")
    search_fields = ("meaning_fa", "lexeme__base_form")
    inlines = [ExampleInline]


@admin.register(Phrase)
class PhraseAdmin(admin.ModelAdmin):
    list_display = ("surface", "meaning_fa", "level", "status")
    search_fields = ("surface", "meaning_fa")


@admin.register(ReadingPassage)
class ReadingPassageAdmin(admin.ModelAdmin):
    list_display = ("title_fa", "lesson", "status")
    search_fields = ("title_fa",)


@admin.register(LessonVocabulary)
class LessonVocabularyAdmin(admin.ModelAdmin):
    list_display = ("lesson", "lexeme", "phrase", "role", "order")
    list_filter = ("role",)


class VocabularyEntryInline(admin.TabularInline):
    model = VocabularyEntry
    extra = 0
    fields = ("order", "german", "article", "meaning_fa", "meaning_en", "word_type")
    ordering = ("order",)


@admin.register(VocabularyChapter)
class VocabularyChapterAdmin(admin.ModelAdmin):
    list_display = ("book", "order", "title_de", "title_fa")
    list_filter = ("book",)
    search_fields = ("title_de", "title_fa")
    inlines = [VocabularyEntryInline]


@admin.register(VocabularyBook)
class VocabularyBookAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "level", "source")
    search_fields = ("title", "slug")


@admin.register(VocabularyEntry)
class VocabularyEntryAdmin(admin.ModelAdmin):
    list_display = ("german", "article", "meaning_fa", "word_type", "is_active", "chapter")
    list_filter = ("is_active", "word_type", "chapter__book")
    search_fields = ("german", "meaning_fa", "meaning_en", "example_en", "collocation_en")


admin.site.register(MediaAsset)
