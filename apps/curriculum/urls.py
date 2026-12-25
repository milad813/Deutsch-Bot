from django.urls import path

from . import a1_views, views

app_name = "curriculum"

urlpatterns = [
    path("", views.home, name="home"),
    path("today/", views.today, name="today"),
    path("courses/", views.courses, name="courses"),
    path("courses/starten-a1/", views.starten_path, name="starten_path"),
    path("courses/starten-a1/review/", a1_views.review_start, name="a1_review_start"),
    path("courses/starten-<str:level>/", views.course_path, name="course_path"),
    path("courses/starten-<str:level>/review/", a1_views.review_start, name="course_review_start"),
    path("lessons/<slug:slug>/vocabulary/words/", a1_views.word_list, name="a1_word_list"),
    path("lessons/<slug:slug>/pilot/<slug:purpose>/", a1_views.pilot_start, name="pilot_start"),
    path("lessons/<slug:slug>/pilot-report/", a1_views.pilot_summary, name="pilot_report"),
    path("lessons/<slug:slug>/vocabulary/quiz/", a1_views.quiz_start, name="a1_quiz_start"),
    path("lessons/<slug:slug>/study/<slug:action>/<slug:part>/", a1_views.study_start, name="a1_study_start"),
    path("lessons/<slug:slug>/sections/<slug:section>/", a1_views.section, name="a1_section"),
    path("progress/", views.progress, name="progress"),
    path("report/weekly/", views.weekly_report, name="weekly_report"),
    path("report/weekly/<str:level>/", views.weekly_report, name="weekly_report_level"),
    path("report/monthly/", views.monthly_report, name="monthly_report"),
    path("report/monthly/<str:level>/", views.monthly_report, name="monthly_report_level"),
    path("lessons/<slug:slug>/", views.lesson_detail, name="lesson_detail"),
    path("lessons/<slug:slug>/start/", views.lesson_start, name="lesson_start"),
]
