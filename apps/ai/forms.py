from urllib.parse import urlsplit

from django import forms
from django.conf import settings

from apps import netguard

from . import crypto


class AIConfigurationForm(forms.Form):
    base_url = forms.CharField(
        max_length=500, required=False, label="Base URL",
        widget=forms.TextInput(attrs={"class": "field-input", "dir": "ltr", "placeholder": "https://api.example.com/v1"}),
    )
    model = forms.CharField(
        max_length=120, required=False, label="مدل",
        widget=forms.TextInput(attrs={"class": "field-input", "dir": "ltr", "placeholder": "gpt-4o-mini"}),
    )
    fast_model = forms.CharField(
        max_length=120, required=False, label="مدل سریع (اختیاری)",
        widget=forms.TextInput(attrs={"class": "field-input", "dir": "ltr", "placeholder": "مثلاً gpt-4o-mini"}),
        help_text="توضیح خطا، پرسش، نقش‌آفرینی و تمرین از این مدل استفاده می‌کنند؛ خالی = مدل اصلی.",
    )
    deep_model = forms.CharField(
        max_length=120, required=False, label="مدل عمیق (اختیاری)",
        widget=forms.TextInput(attrs={"class": "field-input", "dir": "ltr", "placeholder": "مثلاً مدل قوی‌تر"}),
        help_text="تصحیح نوشته از این مدل استفاده می‌کند؛ خالی = مدل اصلی.",
    )
    api_key = forms.CharField(
        required=False, label="کلید API",
        widget=forms.PasswordInput(
            attrs={"class": "field-input", "autocomplete": "new-password", "dir": "ltr", "spellcheck": "false"}
        ),
        help_text="خالی بگذار تا کلید قبلی حفظ شود.",
    )
    clear_key = forms.BooleanField(required=False, label="کلید ذخیره‌شده حذف شود")
    enabled = forms.BooleanField(required=False, label="هوش مصنوعی فعال باشد")
    daily_limit = forms.IntegerField(
        min_value=1, max_value=500, initial=40, label="سقف درخواست روزانه",
        widget=forms.NumberInput(attrs={"class": "field-input"}),
    )
    timeout_seconds = forms.IntegerField(
        min_value=5, max_value=60, initial=25, label="مهلت پاسخ (ثانیه)",
        widget=forms.NumberInput(attrs={"class": "field-input"}),
    )

    def __init__(self, *args, config=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.config = config
        if config is not None and not self.is_bound:
            self.fields["base_url"].initial = config.base_url
            self.fields["model"].initial = config.model
            self.fields["fast_model"].initial = config.fast_model
            self.fields["deep_model"].initial = config.deep_model
            self.fields["enabled"].initial = config.enabled
            self.fields["daily_limit"].initial = config.daily_limit
            self.fields["timeout_seconds"].initial = config.timeout_seconds

    def clean_base_url(self):
        value = (self.cleaned_data.get("base_url") or "").strip()
        if not value:
            return ""
        parts = urlsplit(value)
        schemes = {"http", "https"} if settings.DEBUG else {"https"}
        if parts.scheme not in schemes or not parts.netloc:
            raise forms.ValidationError("آدرس باید با https شروع شود و میزبان داشته باشد.")
        if parts.username or parts.password:
            raise forms.ValidationError("آدرس نباید نام کاربری یا گذرواژه داشته باشد.")
        if len(value) > 500:
            raise forms.ValidationError("آدرس بیش از حد بلند است.")
        host = (parts.hostname or "").lower()
        if not host or host == "localhost" or host.endswith(".local") or netguard.is_forbidden_ip(host):
            raise forms.ValidationError("آدرس نمی‌تواند به میزبان داخلی اشاره کند.")
        return value

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("clear_key") and cleaned.get("enabled"):
            self.add_error("clear_key", "برای فعال‌ماندن اتصال، ابتدا کلید تازه وارد کن.")
            return cleaned
        if cleaned.get("clear_key"):
            return cleaned
        key = (cleaned.get("api_key") or "").strip()
        has_existing = bool(self.config and self.config.has_key)
        if cleaned.get("enabled") and not key and not has_existing:
            self.add_error("api_key", "برای فعال‌کردن، کلید API لازم است.")
        if cleaned.get("enabled") and not (cleaned.get("base_url") and cleaned.get("model")):
            raise forms.ValidationError("برای فعال‌کردن، آدرس و مدل لازم است.")
        return cleaned

    def save(self, user):
        config = self.config
        config.base_url = self.cleaned_data.get("base_url", "")
        config.model = self.cleaned_data.get("model", "")
        config.fast_model = self.cleaned_data.get("fast_model", "")
        config.deep_model = self.cleaned_data.get("deep_model", "")
        config.enabled = bool(self.cleaned_data.get("enabled"))
        config.daily_limit = self.cleaned_data["daily_limit"]
        config.timeout_seconds = self.cleaned_data["timeout_seconds"]
        config.updated_by = user
        key = (self.cleaned_data.get("api_key") or "").strip()
        if self.cleaned_data.get("clear_key"):
            config.encrypted_key = ""
            config.key_last4 = ""
        elif key:
            config.encrypted_key = crypto.encrypt(key)
            config.key_last4 = crypto.key_last4(key)
        config.save()
        return config
