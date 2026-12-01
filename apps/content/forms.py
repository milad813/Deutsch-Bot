"""Forms for authoring the shared vocabulary bank."""
from django import forms

from .models import WORD_TYPE_FA, VocabularyChapter
from .parsing import parse_article


class VocabularyEntryForm(forms.Form):
    chapter = forms.ModelChoiceField(
        queryset=VocabularyChapter.objects.none(),
        label="درس",
        widget=forms.Select(attrs={"class": "field-input"}),
    )
    german = forms.CharField(
        max_length=200,
        label="واژهٔ آلمانی",
        widget=forms.TextInput(attrs={"class": "field-input", "dir": "ltr", "lang": "de"}),
    )
    word_type = forms.ChoiceField(
        choices=[(name, name) for name in WORD_TYPE_FA],
        label="نوع واژه",
        widget=forms.Select(attrs={"class": "field-input"}),
    )
    article = forms.ChoiceField(
        choices=[("", "—"), ("der", "der"), ("die", "die"), ("das", "das")],
        required=False,
        label="آرتیکل",
        widget=forms.Select(attrs={"class": "field-input"}),
    )
    plural = forms.CharField(
        max_length=120, required=False, label="جمع",
        widget=forms.TextInput(attrs={"class": "field-input", "dir": "ltr", "lang": "de"}),
    )
    verb_forms = forms.CharField(
        max_length=200, required=False, label="شکل‌های فعل",
        help_text="با | جدا کن: گذشتهٔ ساده | Partizip II",
        widget=forms.TextInput(attrs={"class": "field-input", "dir": "ltr", "lang": "de"}),
    )
    meaning_fa = forms.CharField(
        max_length=200, label="معنی فارسی",
        widget=forms.TextInput(attrs={"class": "field-input"}),
    )
    meaning_en = forms.CharField(
        max_length=200, required=False, label="معنی انگلیسی",
        widget=forms.TextInput(attrs={"class": "field-input", "dir": "ltr", "lang": "en"}),
    )
    example_de = forms.CharField(
        required=False, label="مثال آلمانی", widget=forms.Textarea(attrs={"class": "field-input", "rows": 2, "dir": "ltr", "lang": "de"})
    )
    example_fa = forms.CharField(
        required=False, label="ترجمهٔ مثال", widget=forms.Textarea(attrs={"class": "field-input", "rows": 2})
    )
    example_en = forms.CharField(
        required=False, label="ترجمهٔ انگلیسی مثال",
        widget=forms.Textarea(attrs={"class": "field-input", "rows": 2, "dir": "ltr", "lang": "en"}),
    )
    collocation_de = forms.CharField(
        max_length=200, required=False, label="ترکیب آلمانی",
        widget=forms.TextInput(attrs={"class": "field-input", "dir": "ltr", "lang": "de"}),
    )
    collocation_fa = forms.CharField(
        max_length=200, required=False, label="ترجمهٔ ترکیب",
        widget=forms.TextInput(attrs={"class": "field-input"}),
    )
    collocation_en = forms.CharField(
        max_length=200, required=False, label="ترجمهٔ انگلیسی ترکیب",
        widget=forms.TextInput(attrs={"class": "field-input", "dir": "ltr", "lang": "en"}),
    )
    link_lesson = forms.BooleanField(
        required=False, initial=True, label="افزودن به مرور درسِ همین فصل",
    )

    def __init__(self, *args, book=None, entry=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.entry = entry
        self.book = book
        if book is not None:
            self.fields["chapter"].queryset = book.chapters.order_by("order")
        if entry is not None:
            self.fields["chapter"].initial = entry.chapter_id
            self.fields["german"].initial = entry.german
            self.fields["word_type"].initial = entry.word_type
            self.fields["article"].initial = entry.article
            self.fields["plural"].initial = entry.plural
            self.fields["verb_forms"].initial = entry.verb_forms
            self.fields["meaning_fa"].initial = entry.meaning_fa
            self.fields["meaning_en"].initial = entry.meaning_en
            self.fields["example_de"].initial = entry.example_de
            self.fields["example_fa"].initial = entry.example_fa
            self.fields["example_en"].initial = entry.example_en
            self.fields["collocation_de"].initial = entry.collocation_de
            self.fields["collocation_fa"].initial = entry.collocation_fa
            self.fields["collocation_en"].initial = entry.collocation_en

    def clean(self):
        cleaned = super().clean()
        word_type = cleaned.get("word_type")
        article = parse_article(
            cleaned.get("article", ""),
            word_type=word_type or "",
            plural=cleaned.get("plural", ""),
        )
        if word_type == "Noun" and not article:
            self.add_error("article", "برای اسم آرتیکل der/die/das لازم است.")
        cleaned["article"] = article

        chapter = cleaned.get("chapter")
        german = (cleaned.get("german") or "").strip()
        if chapter and german:
            duplicate = chapter.entries.filter(german=german)
            if self.entry is not None and self.entry.pk:
                duplicate = duplicate.exclude(pk=self.entry.pk)
            if duplicate.exists():
                self.add_error("german", "این واژه در همین درس قبلاً ثبت شده است.")
        return cleaned
