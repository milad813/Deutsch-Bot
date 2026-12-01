"""Content: lexemes, senses, forms, phrases, examples, passages, media (spec 8, 21.1).

A word is a structured entry (lexeme + sense), never a bare translation
string. German-specific facts (article, plural, verb valency) are first-class
fields, not text blobs.
"""
import uuid

from django.core.exceptions import ValidationError
from django.db import models

from apps.curriculum.models import CEFRLevel, ContentStatus, Lesson


class Article(models.TextChoices):
    DER = "der", "der"
    DIE = "die", "die"
    DAS = "das", "das"
    NONE = "none", "بدون آرتیکل"


class PartOfSpeech(models.TextChoices):
    NOUN = "noun", "اسم"
    VERB = "verb", "فعل"
    VERB_PHRASE = "verb_phrase", "عبارت فعلی"
    PHRASE = "phrase", "عبارت چندواژه‌ای"
    OTHER = "other", "سایر"


class Register(models.TextChoices):
    NEUTRAL = "neutral", "خنثی"
    FORMAL = "formal", "رسمی"
    INFORMAL = "informal", "دوستانه"


class Lexeme(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    base_form = models.CharField(max_length=120)
    part_of_speech = models.CharField(max_length=16, choices=PartOfSpeech.choices)
    article = models.CharField(
        max_length=8,
        choices=Article.choices,
        blank=True,
        help_text="فقط برای اسم؛ برای غیراسم‌ها خالی",
    )
    plural_form = models.CharField(max_length=120, blank=True)
    level = models.CharField(max_length=8, choices=CEFRLevel.choices, default=CEFRLevel.A1)
    ipa = models.CharField(max_length=120, blank=True, help_text="P1")
    source = models.CharField(max_length=200, blank=True)
    license = models.CharField(max_length=120, blank=True)
    status = models.CharField(max_length=16, choices=ContentStatus.choices, default=ContentStatus.DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["base_form"]
        indexes = [models.Index(fields=["part_of_speech", "status"])]

    def __str__(self) -> str:
        if self.part_of_speech == PartOfSpeech.NOUN and self.article:
            return f"{self.article} {self.base_form}"
        return self.base_form

    def clean(self) -> None:
        if self.part_of_speech == PartOfSpeech.NOUN:
            if self.article not in {Article.DER, Article.DIE, Article.DAS}:
                raise ValidationError("برای اسم باید آرتیکل der/die/das ثبت شود.")
        else:
            self.article = ""
            self.plural_form = ""


class Sense(models.Model):
    """One specific meaning in context (spec 8.1)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lexeme = models.ForeignKey(Lexeme, on_delete=models.CASCADE, related_name="senses")
    meaning_fa = models.CharField(max_length=200)
    meaning_en = models.CharField(max_length=200, blank=True)
    register = models.CharField(max_length=16, choices=Register.choices, default=Register.NEUTRAL)
    topic = models.CharField(max_length=120, blank=True)
    contextual_note_fa = models.TextField(blank=True)
    status = models.CharField(max_length=16, choices=ContentStatus.choices, default=ContentStatus.DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["lexeme__base_form", "meaning_fa"]

    def __str__(self) -> str:
        return f"{self.lexeme} — {self.meaning_fa}"


class WordForm(models.Model):
    """An inflected surface form with grammatical features (spec 8.1)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lexeme = models.ForeignKey(Lexeme, on_delete=models.CASCADE, related_name="forms")
    surface = models.CharField(max_length=120)
    features = models.JSONField(default=dict, help_text='{"schema_version": 1, "gram": {...}}')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["lexeme__base_form", "surface"]
        indexes = [models.Index(fields=["lexeme"])]

    def __str__(self) -> str:
        return f"{self.lexeme} · {self.surface}"


class Phrase(models.Model):
    """A multiword unit practised as one item (spec 8.1) — not split arbitrarily."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    surface = models.CharField(max_length=200, unique=True)
    meaning_fa = models.CharField(max_length=200)
    meaning_en = models.CharField(max_length=200, blank=True)
    level = models.CharField(max_length=8, choices=CEFRLevel.choices, default=CEFRLevel.A1)
    note_fa = models.TextField(blank=True)
    source = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=16, choices=ContentStatus.choices, default=ContentStatus.DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["surface"]

    def __str__(self) -> str:
        return self.surface


class Example(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    sense = models.ForeignKey(Sense, on_delete=models.CASCADE, related_name="examples")
    text_de = models.TextField()
    text_fa = models.TextField(blank=True)
    text_en = models.TextField(blank=True)
    source = models.CharField(max_length=200, blank=True)
    is_canonical = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_canonical", "text_de"]

    def __str__(self) -> str:
        return self.text_de


class ReadingPassage(models.Model):
    """A short reading text / dialog (authored content, spec 14.2)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="passages", null=True, blank=True)
    title_fa = models.CharField(max_length=200, blank=True)
    lines = models.JSONField(default=list, help_text="لیست خطوط گفت‌وگو یا پاراگراف‌ها با schema_version")
    translation_fa = models.TextField(blank=True, help_text="ترجمه فقط پس از تلاش نمایش داده می‌شود")
    source = models.CharField(max_length=200, blank=True)
    license = models.CharField(max_length=120, blank=True)
    status = models.CharField(max_length=16, choices=ContentStatus.choices, default=ContentStatus.DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["title_fa"]

    def __str__(self) -> str:
        return self.title_fa or f"Passage {self.id}"


class LessonVocabulary(models.Model):
    """Many-to-many lesson ↔ vocabulary with order and target/review role (spec 8.1)."""

    ROLE_TARGET = "target"
    ROLE_REVIEW = "review"
    ROLE_RECOGNITION = "recognition"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="vocabulary")
    lexeme = models.ForeignKey(Lexeme, on_delete=models.CASCADE, related_name="lesson_links", null=True, blank=True)
    phrase = models.ForeignKey(Phrase, on_delete=models.CASCADE, related_name="lesson_links", null=True, blank=True)
    role = models.CharField(max_length=16, default=ROLE_TARGET)
    night_number = models.PositiveSmallIntegerField(null=True, blank=True)
    order = models.PositiveIntegerField()

    class Meta:
        ordering = ["lesson", "order"]
        constraints = [
            models.UniqueConstraint(fields=["lesson", "order"], name="unique_vocab_order_per_lesson"),
            models.CheckConstraint(
                condition=models.Q(lexeme__isnull=False, phrase__isnull=True)
                | models.Q(lexeme__isnull=True, phrase__isnull=False),
                name="vocab_item_is_lexeme_or_phrase",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.lesson} · {self.lexeme or self.phrase}"

    def clean(self) -> None:
        if bool(self.lexeme_id) == bool(self.phrase_id):
            raise ValidationError("دقیقاً یکی از lexeme یا phrase باید انتخاب شود.")


WORD_TYPE_FA = {
    "Noun": "اسم",
    "Verb": "فعل",
    "Adjective": "صفت",
    "Adverb": "قید",
    "Phrase": "عبارت",
    "Number": "عدد",
    "Preposition": "حرف اضافه",
    "Interjection": "اصطلاح",
    "Pronoun": "ضمیر",
    "Determiner": "حرف تعریف",
    "Conjunction": "حرف ربط",
}


class VocabularyBook(models.Model):
    """A learner-facing word list grouped by textbook chapter (Starten Wir)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.SlugField(max_length=120, unique=True)
    title = models.CharField(max_length=200)
    level = models.CharField(max_length=8, choices=CEFRLevel.choices, default=CEFRLevel.A1)
    source = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["title"]

    def __str__(self) -> str:
        return self.title


class VocabularyChapter(models.Model):
    """One textbook lesson inside a word list (order + German/Persian title)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    book = models.ForeignKey(VocabularyBook, on_delete=models.CASCADE, related_name="chapters")
    order = models.PositiveIntegerField()
    title_de = models.CharField(max_length=200)
    title_fa = models.CharField(max_length=200)
    # Authored link to the app lesson that teaches/uses this chapter's words.
    lesson = models.ForeignKey(
        "curriculum.Lesson",
        on_delete=models.SET_NULL,
        related_name="vocabulary_chapters",
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["book", "order"]
        constraints = [models.UniqueConstraint(fields=["book", "order"], name="unique_vocab_chapter_order")]

    def __str__(self) -> str:
        return f"{self.book} · {self.order} · {self.title_de}"


class VocabularyEntry(models.Model):
    """A row exactly as authored in the source word list.

    Presentation facts (article, plural, verb forms, example, collocation)
    are kept verbatim so the word list renders faithfully; the linked
    lexeme/sense make the same row usable by practice and review later.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    chapter = models.ForeignKey(VocabularyChapter, on_delete=models.CASCADE, related_name="entries")
    order = models.PositiveIntegerField()
    lexeme = models.ForeignKey(Lexeme, on_delete=models.SET_NULL, related_name="vocab_entries", null=True, blank=True)
    phrase = models.ForeignKey(Phrase, on_delete=models.SET_NULL, related_name="vocab_entries", null=True, blank=True)
    sense = models.ForeignKey(Sense, on_delete=models.SET_NULL, related_name="vocab_entries", null=True, blank=True)
    german = models.CharField(max_length=200)
    word_type = models.CharField(max_length=32)
    is_active = models.BooleanField(default=True, db_index=True)
    article = models.CharField(max_length=8, blank=True)
    plural = models.CharField(max_length=120, blank=True)
    verb_forms = models.CharField(max_length=200, blank=True)
    meaning_fa = models.CharField(max_length=200)
    meaning_en = models.CharField(max_length=200, blank=True)
    example_de = models.TextField(blank=True)
    example_fa = models.TextField(blank=True)
    example_en = models.TextField(blank=True)
    collocation_de = models.CharField(max_length=200, blank=True)
    collocation_fa = models.CharField(max_length=200, blank=True)
    collocation_en = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["chapter", "order"]
        constraints = [models.UniqueConstraint(fields=["chapter", "order"], name="unique_vocab_entry_order")]
        indexes = [
            models.Index(fields=["german"]),
            models.Index(fields=["meaning_fa"]),
        ]

    def __str__(self) -> str:
        return f"{self.german} — {self.meaning_fa}"

    @property
    def spoken_german(self) -> str:
        if self.article:
            return f"{self.article} {self.german}"
        return self.german

    @property
    def word_type_fa(self) -> str:
        return WORD_TYPE_FA.get(self.word_type, self.word_type)


class MediaAsset(models.Model):
    """Audio/image with owner/visibility, license, checksum (spec 21.1)."""

    class Kind(models.TextChoices):
        AUDIO = "audio", "صوت"
        IMAGE = "image", "تصویر"

    class Visibility(models.TextChoices):
        PUBLIC = "public", "عمومی"
        PRIVATE = "private", "خصوصی"

    class AssetStatus(models.TextChoices):
        PROCESSING = "processing", "در پردازش"
        READY = "ready", "آماده"
        FAILED = "failed", "ناموفق"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    kind = models.CharField(max_length=16, choices=Kind.choices)
    file = models.FileField(upload_to="media/%Y/%m/", blank=True)
    owner = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="media_assets", null=True, blank=True)
    visibility = models.CharField(max_length=16, choices=Visibility.choices, default=Visibility.PRIVATE)
    source = models.CharField(max_length=200, blank=True)
    license = models.CharField(max_length=120, blank=True)
    checksum_sha256 = models.CharField(max_length=64, blank=True)
    status = models.CharField(max_length=16, choices=AssetStatus.choices, default=AssetStatus.PROCESSING)
    size_bytes = models.PositiveBigIntegerField(null=True, blank=True)
    duration_ms = models.PositiveIntegerField(null=True, blank=True)
    transcript_de = models.TextField(blank=True, help_text="رونوشت آلمانی؛ فقط سمت سرور تا بعد از تلاش")
    transcript_source = models.CharField(max_length=16, blank=True, help_text="manual / ocr / asr")
    source_ref = models.CharField(max_length=200, blank=True, db_index=True, help_text="مثل starten-a1:KB:L01:A1")
    book_ref = models.CharField(max_length=120, blank=True, help_text="صفحه/تمرین مرجع")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.kind} · {self.status} · {self.id}"
