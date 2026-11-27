from pathlib import Path
import re

from django.conf import settings

from apps.curriculum.templatetags.fa_dates import fa_date, fa_number


def test_fa_number_preserves_punctuation_and_converts_digits():
    assert fa_number("12.5%") == "۱۲.۵%"
    assert fa_number(15) == "۱۵"
    assert fa_number("۲۰۲۶") == "۲۰۲۶"


def test_fa_date_is_jalali_with_persian_digits():
    class D:
        year, month, day = 2026, 11, 24

    rendered = fa_date(D())
    assert "آذر" in rendered
    assert "۱۴۰۵" in rendered


def test_icon_sprite_has_required_symbols():
    svg = (Path(settings.BASE_DIR) / "static" / "icons" / "ui.svg").read_text(encoding="utf-8")
    for name in [
        "home", "book", "repeat", "chart", "alert", "settings", "user",
        "sun", "moon", "lightbulb", "eye", "check", "clock", "play", "pause",
        "x", "menu", "chevron-down", "logout", "lock",
    ]:
        assert f'id="{name}"' in svg


def test_css_has_accessible_tokens_and_motion_guards():
    css = (Path(settings.BASE_DIR) / "static" / "css" / "app.css").read_text(encoding="utf-8")
    assert "--text-faint: #8b91a6" in css
    assert "--btn-primary-bg: #4338ca" in css
    assert "prefers-reduced-motion" in css
    assert "env(safe-area-inset-bottom)" in css
    assert "scroll-padding-top: 5rem" in css


def test_filter_tabs_have_minimum_touch_dimensions():
    css = (Path(settings.BASE_DIR) / "static" / "css" / "app.css").read_text(encoding="utf-8")
    rule = re.search(r"\.filter-tab\s*\{([^}]*)\}", css)
    assert rule is not None
    assert "min-width: 44px" in rule.group(1)
    assert "min-height: 44px" in rule.group(1)


def test_progress_inline_link_has_minimum_touch_height():
    css = (Path(settings.BASE_DIR) / "static" / "css" / "app.css").read_text(encoding="utf-8")
    rule = re.search(r"\.goal-note a\s*\{([^}]*)\}", css)
    assert rule is not None
    assert "min-height: 44px" in rule.group(1)


def test_today_lesson_card_actions_have_minimum_touch_dimensions():
    css = (Path(settings.BASE_DIR) / "static" / "css" / "app.css").read_text(encoding="utf-8")
    for selector in (r"\.lesson-card-footer \.text-link", r"\.btn-sm"):
        rule = re.search(selector + r"\s*\{([^}]*)\}", css)
        assert rule is not None
        assert "min-width: 44px" in rule.group(1)
        assert "min-height: 44px" in rule.group(1)


def test_shell_brand_and_skip_link_have_minimum_touch_height():
    css = (Path(settings.BASE_DIR) / "static" / "css" / "app.css").read_text(encoding="utf-8")
    for selector in (r"\.skip-link", r"\.nav-brand"):
        rule = re.search(selector + r"\s*\{([^}]*)\}", css)
        assert rule is not None
        assert "min-height: 44px" in rule.group(1)


def test_article_chips_follow_system_dark_mode_without_manual_class():
    css = (Path(settings.BASE_DIR) / "static" / "css" / "app.css").read_text(encoding="utf-8")
    for article in ("der", "die", "das"):
        assert f"html:not(.light) .article-{article}" in css
