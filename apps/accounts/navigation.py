"""Map the resolved view to the primary navigation item that should be marked."""
_APP_MAP = {
    ("curriculum", "home"): "home",
    ("curriculum", "today"): "today",
    ("curriculum", "courses"): "courses",
    ("curriculum", "starten_path"): "courses",
    ("curriculum", "course_path"): "courses",
    ("curriculum", "course_review_start"): "courses",
    ("curriculum", "lesson_detail"): "courses",
    ("curriculum", "lesson_start"): "courses",
    ("curriculum", "a1_section"): "courses",
    ("curriculum", "a1_word_list"): "courses",
    ("curriculum", "progress"): "progress",
    ("curriculum", "weekly_report"): "progress",
    ("curriculum", "weekly_report_level"): "progress",
    ("curriculum", "monthly_report"): "progress",
    ("curriculum", "monthly_report_level"): "progress",
    ("grammar", "index"): "grammar",
    ("grammar", "detail"): "grammar",
    ("content", "vocabulary"): "vocabulary",
    ("content", "manage_list"): "vocabulary",
    ("content", "entry_new"): "vocabulary",
    ("content", "entry_edit"): "vocabulary",
    ("content", "entry_hide"): "vocabulary",
    ("content", "import_csv"): "vocabulary",
    ("content", "import_confirm"): "vocabulary",
    ("content", "export_csv"): "vocabulary",
    ("content", "entry_known"): "vocabulary",
    ("content", "entry_reset"): "vocabulary",
    ("learning", "runner"): "runner",
    ("learning", "homework"): "courses",
    ("learning", "goethe_sample"): "sample",
    ("reviews", "queue"): "reviews",
    ("reviews", "start"): "reviews",
    ("mistakes", "list"): "mistakes",
    ("mistakes", "practice"): "mistakes",
    ("mistakes", "archive"): "mistakes",
    ("mistakes", "ignore"): "mistakes",
    ("mistakes", "report"): "mistakes",
    ("accounts", "settings"): "settings",
    ("", "settings"): "settings",
    ("", "manage"): "settings",
    ("", "ai_settings"): "settings",
    ("", "settings_export"): "settings",
    ("ai", "drill"): "today",
    ("ai", "roleplay"): "courses",
    ("ai", "roleplay_reply"): "courses",
    ("ai", "roleplay_finish"): "courses",
}


def nav_key_for_match(match) -> str:
    if match is None:
        return "none"
    return _APP_MAP.get((match.app_name, match.url_name), "none")


def nav_key_for_request(request) -> str:
    return nav_key_for_match(getattr(request, "resolver_match", None))
