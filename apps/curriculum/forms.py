"""Learner-facing forms."""
from django import forms

from apps.accounts.models import User


class DailyGoalForm(forms.ModelForm):
    """Editable daily goal (spec 16.2: minutes and new words shown separately)."""

    class Meta:
        model = User
        fields = ["daily_goal_minutes", "daily_goal_new_words"]
        labels = {
            "daily_goal_minutes": "هدف دقیقهٔ روزانه",
            "daily_goal_new_words": "هدف واژهٔ جدید روزانه",
        }
        widgets = {
            "daily_goal_minutes": forms.NumberInput(attrs={"min": 1, "max": 240, "class": "field-input", "id": "goal-minutes", "style": "max-width: 8rem;"}),
            "daily_goal_new_words": forms.NumberInput(attrs={"min": 0, "max": 100, "class": "field-input", "id": "goal-words", "style": "max-width: 8rem;"}),
        }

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
