"""Persian (Jalali) date formatting — dependency-free.

The learner UI is Persian (spec 17.2); raw UTC Gregorian datetimes read as
noise. ``fa_datetime`` converts an aware datetime to the request user's
activated local timezone (via ``timezone.localtime``) and renders it as a
Jalali date with Persian digits, e.g. «۲۸ آبان، ۲۱:۴۰».
"""
from django import template
from django.utils import timezone

from apps.learning.jalali import FA_DIGITS, JALALI_MONTHS, to_jalali

register = template.Library()


def _fa_number(value) -> str:
    return str(value).translate(FA_DIGITS)


@register.filter
def fa_datetime(value) -> str:
    """Aware datetime → «۲۸ آبان ۱۴۰۵، ۲۱:۴۰» in the active local timezone."""
    if value is None:
        return ""
    local = timezone.localtime(value) if timezone.is_aware(value) else value
    jy, jm, jd = to_jalali(local.year, local.month, local.day)
    return f"{_fa_number(jd)} {JALALI_MONTHS[jm - 1]} {_fa_number(jy)}، {_fa_number(local.strftime('%H:%M'))}"


@register.filter
def fa_date(value) -> str:
    """Date → «۲۸ آبان ۱۴۰۵»."""
    if value is None:
        return ""
    jy, jm, jd = to_jalali(value.year, value.month, value.day)
    return f"{_fa_number(jd)} {JALALI_MONTHS[jm - 1]} {_fa_number(jy)}"


@register.filter
def fa_number(value) -> str:
    """Latin digits → Persian digits; punctuation and signs are preserved."""
    return str(value).translate(FA_DIGITS)
