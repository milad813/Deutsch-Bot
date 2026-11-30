"""Authentication forms — invite-only, no public signup (spec 3.2)."""
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm, SetPasswordForm

from .models import User

TIMEZONE_CHOICES = [
    ("Asia/Tehran", "تهران"),
    ("Europe/Berlin", "برلین"),
    ("UTC", "UTC"),
    ("Asia/Istanbul", "استانبول"),
    ("Europe/Vienna", "وین"),
    ("Europe/London", "لندن"),
]


class LoginForm(AuthenticationForm):
    error_messages = {
        "invalid_login": "نام کاربری یا گذرواژه درست نیست.",
        "inactive": "این حساب غیرفعال است.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            current = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = (current + " field-input").strip()
        self.fields["username"].widget.attrs.update(
            {"autofocus": True, "autocomplete": "username", "aria-describedby": "username-error"}
        )
        self.fields["password"].widget.attrs.update(
            {"autocomplete": "current-password", "aria-describedby": "password-error"}
        )


class PasswordResetRequestForm(PasswordResetForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].widget.attrs.update({"class": "field-input", "autocomplete": "email"})


class SetNewPasswordForm(SetPasswordForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "field-input"


class SettingsForm(forms.ModelForm):
    timezone = forms.ChoiceField(
        choices=TIMEZONE_CHOICES,
        label="منطقهٔ زمانی",
        # invalid choices are rejected before clean_timezone runs; keep the
        # message in the UI language instead of Django's English default.
        error_messages={"invalid_choice": "منطقهٔ زمانی معتبر نیست."},
    )
    tts_rate = forms.ChoiceField(
        choices=[("0.8", "آهسته"), ("0.9", "معمولی"), ("1.0", "سریع"), ("1.1", "خیلی سریع")],
        required=False,
        label="سرعت خواندن",
    )
    reminder_enabled = forms.BooleanField(required=False, label="یادآور روزانه")
    reminder_time = forms.TimeField(
        required=False,
        label="ساعت یادآور",
        widget=forms.TimeInput(attrs={"type": "time", "class": "field-input"}),
    )
    reminder_consent = forms.BooleanField(required=False, label="رضایت برای یادآور روزانه")

    class Meta:
        model = User
        fields = [
            "display_name",
            "timezone",
            "daily_goal_minutes",
            "daily_goal_new_words",
            "tts_autoplay",
            "tts_voice_name",
            "tts_rate",
            "reminder_enabled",
            "reminder_time",
        ]
        # Persian labels are explicit: model-derived labels would be English
        # field names in the middle of a Persian RTL form.
        labels = {
            "display_name": "نام نمایشی",
            "daily_goal_minutes": "دقیقه در روز",
            "daily_goal_new_words": "واژهٔ جدید در روز",
            "tts_autoplay": "پخش خودکار تلفظ واژه",
            "tts_voice_name": "صدای آلمانی",
            "reminder_enabled": "یادآور روزانه",
            "reminder_time": "ساعت یادآور",
        }
        widgets = {
            "display_name": forms.TextInput(attrs={"class": "field-input", "autocomplete": "name"}),
            "daily_goal_minutes": forms.NumberInput(attrs={"class": "field-input", "min": 1, "max": 240}),
            "daily_goal_new_words": forms.NumberInput(attrs={"class": "field-input", "min": 0, "max": 100}),
            "tts_voice_name": forms.HiddenInput(),
            "tts_autoplay": forms.CheckboxInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        current = self.instance.timezone if self.instance and self.instance.pk else "Asia/Tehran"
        choices = dict(self.fields["timezone"].choices)
        if current and current not in choices:
            self.fields["timezone"].choices = [(current, current)] + TIMEZONE_CHOICES
        self.fields["timezone"].initial = current
        self.fields["tts_rate"].widget.attrs["class"] = "field-input"

    def clean_timezone(self):
        value = self.cleaned_data["timezone"]
        try:
            ZoneInfo(value)
        except ZoneInfoNotFoundError:
            raise forms.ValidationError("منطقهٔ زمانی معتبر نیست.") from None
        return value

    def clean_tts_voice_name(self):
        value = (self.cleaned_data.get("tts_voice_name") or "").strip()
        if not value and self.instance and self.instance.tts_voice_name:
            # A browser without JS cannot populate the hidden voice field.
            return self.instance.tts_voice_name
        return value

    def clean_tts_rate(self):
        value = self.cleaned_data.get("tts_rate") or ""
        if not value:
            return self.instance.tts_rate if self.instance and self.instance.pk else "0.9"
        return value

    def clean(self):
        data = super().clean()
        if data.get("reminder_enabled"):
            from apps.accounts import reminders

            if not data.get("reminder_time"):
                self.add_error("reminder_time", "برای یادآور روزانه، ساعت را انتخاب کن.")
            if not data.get("reminder_consent") and not reminders.has_reminder_consent(self.instance):
                self.add_error("reminder_consent", "برای فعال‌کردن یادآور، رضایت لازم است.")
        return data

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            from apps.accounts import reminders

            enabled = bool(self.cleaned_data.get("reminder_enabled")) and bool(
                self.cleaned_data.get("reminder_time")
            )
            if not enabled and user.reminder_enabled:
                user.reminder_enabled = False
                user.save(update_fields=["reminder_enabled"])
            reminders.set_reminder_consent(user, enabled)
        return user

    # Same bounds as curriculum DailyGoalForm: the two pages edit the same
    # fields, so the server-side rule must not differ between them (the
    # browser min/max attributes are hints only).
    def clean_daily_goal_minutes(self):
        value = self.cleaned_data["daily_goal_minutes"]
        if not 1 <= value <= 240:
            raise forms.ValidationError("هدف روزانه بین ۱ تا ۲۴۰ دقیقه است.")
        return value

    def clean_daily_goal_new_words(self):
        value = self.cleaned_data["daily_goal_new_words"]
        if not 0 <= value <= 100:
            raise forms.ValidationError("تعداد واژهٔ جدید بین ۰ تا ۱۰۰ است.")
        return value
