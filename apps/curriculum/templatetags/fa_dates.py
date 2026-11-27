"""Persian (Jalali) date formatting — dependency-free.

The learner UI is Persian (spec 17.2); raw UTC Gregorian datetimes read as
noise. ``fa_datetime`` converts an aware datetime to the request user's
activated local timezone (via ``timezone.localtime``) and renders it as a
Jalali date with Persian digits, e.g. «۲۸ آبان، ۲۱:۴۰».
"""
from django import template
from django.utils import timezone

register = template.Library()

_JALALI_MONTHS = [
    "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند",
]

_FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def _to_jalali(gy: int, gm: int, gd: int) -> tuple[int, int, int]:
    """Gregorian → Jalali (standard algorithm, valid for 1178–1634 AP)."""
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    gy2 = gy + 1 if gm > 2 else gy
    days = (
        355666 + (365 * gy) + ((gy2 + 3) // 4) - ((gy2 + 99) // 100)
        + ((gy2 + 399) // 400) + gd + g_d_m[gm - 1]
    )
    jy = -1595 + (33 * (days // 12053))
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm = 1 + (days // 31)
        jd = 1 + (days % 31)
    else:
        jm = 7 + ((days - 186) // 30)
        jd = 1 + ((days - 186) % 30)
    return jy, jm, jd


def _fa_number(value) -> str:
    return str(value).translate(_FA_DIGITS)


@register.filter
def fa_datetime(value) -> str:
    """Aware datetime → «۲۸ آبان ۱۴۰۵، ۲۱:۴۰» in the active local timezone."""
    if value is None:
        return ""
    local = timezone.localtime(value) if timezone.is_aware(value) else value
    jy, jm, jd = _to_jalali(local.year, local.month, local.day)
    return f"{_fa_number(jd)} {_JALALI_MONTHS[jm - 1]} {_fa_number(jy)}، {_fa_number(local.strftime('%H:%M'))}"


@register.filter
def fa_date(value) -> str:
    """Date → «۲۸ آبان ۱۴۰۵»."""
    if value is None:
        return ""
    jy, jm, jd = _to_jalali(value.year, value.month, value.day)
    return f"{_fa_number(jd)} {_JALALI_MONTHS[jm - 1]} {_fa_number(jy)}"


@register.filter
def fa_number(value) -> str:
    """Latin digits → Persian digits; punctuation and signs are preserved."""
    return str(value).translate(_FA_DIGITS)
