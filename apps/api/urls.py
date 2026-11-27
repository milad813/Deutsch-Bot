from django.urls import path

from apps.ai import api as ai_api
from apps.content import views as content_views
from apps.reviews import views as review_views

from . import session_views, views

app_name = "api"

urlpatterns = [
    path("me/", views.me, name="me"),
    path("goals/", views.goals, name="goals"),
    path("today/", views.today, name="today"),
    path("courses/", views.courses, name="courses"),
    path("lessons/<slug:slug>/", views.lesson_detail, name="lesson_detail"),
    path("progress/", views.progress, name="progress"),
    path("reviews/", views.reviews, name="reviews"),
    path("reviews/start/", views.reviews_start, name="reviews_start"),
    path("reviews/cards/<uuid:card_id>/known/", review_views.card_known, name="review_card_known"),
    path("reviews/cards/<uuid:card_id>/reset/", review_views.card_reset, name="review_card_reset"),
    path("vocabulary/entries/<uuid:entry_id>/known/", content_views.entry_known, name="vocabulary_entry_known"),
    path("vocabulary/entries/<uuid:entry_id>/reset/", content_views.entry_reset, name="vocabulary_entry_reset"),
    path("mistakes/", views.mistakes, name="mistakes"),
    path("mistakes/practice/", views.mistakes_practice, name="mistakes_practice"),
    path("mistakes/<uuid:error_id>/archive/", views.mistakes_archive, name="mistakes_archive"),
    path("mistakes/<uuid:error_id>/ignore/", views.mistakes_ignore, name="mistakes_ignore"),
    path("mistakes/<uuid:error_id>/report/", views.mistakes_report, name="mistakes_report"),
    path("settings/", views.settings, name="settings"),
    path("ai/status/", ai_api.status, name="ai_status"),
    path("ai/connection/", ai_api.connection, name="ai_connection"),
    path("ai/test/", ai_api.test_connection, name="ai_test"),
    path("ai/explain/", ai_api.explain, name="ai_explain"),
    path("ai/writing/", ai_api.writing, name="ai_writing"),
    path("ai/ask/", ai_api.ask, name="ai_ask"),
    path("ai/drill/", ai_api.drill, name="ai_drill"),
    path("ai/night-summary/", ai_api.night_summary, name="ai_night_summary"),
    path("ai/weekly-summary/", ai_api.weekly_summary, name="ai_weekly_summary"),
    path("ai/error-summary/", ai_api.error_summary, name="ai_error_summary"),
    path("ai/roleplay/start/", ai_api.roleplay_start, name="ai_roleplay_start"),
    path("ai/roleplay/<uuid:conversation_id>/reply/", ai_api.roleplay_reply, name="ai_roleplay_reply"),
    path("ai/roleplay/<uuid:conversation_id>/finish/", ai_api.roleplay_finish, name="ai_roleplay_finish"),
    path("sessions/", session_views.start, name="session_start"),
    path("sessions/<uuid:session_id>/", session_views.snapshot, name="session_snapshot"),
    path("sessions/<uuid:session_id>/present/<int:order>/", session_views.present, name="session_present"),
    path("sessions/<uuid:session_id>/attempts/<int:order>/", session_views.attempt, name="session_attempt"),
    path("sessions/<uuid:session_id>/hint/<int:order>/", session_views.hint, name="session_hint"),
    path("sessions/<uuid:session_id>/observe/<int:order>/", session_views.observe, name="session_observe"),
    path("sessions/<uuid:session_id>/unavailable/<int:order>/", session_views.unavailable, name="session_unavailable"),
    path("sessions/<uuid:session_id>/advance/", session_views.advance, name="session_advance"),
    path("sessions/<uuid:session_id>/pause/", session_views.pause, name="session_pause"),
    path("sessions/<uuid:session_id>/resume/", session_views.resume, name="session_resume"),
    path("sessions/<uuid:session_id>/cancel/", session_views.cancel, name="session_cancel"),
    path("sessions/<uuid:session_id>/finish/", session_views.finish, name="session_finish"),
]
