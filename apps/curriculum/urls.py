from django.urls import path

from . import views

app_name = "curriculum"

urlpatterns = [
    path("", views.home, name="home"),
    path("today/", views.today, name="today"),
    path("courses/", views.courses, name="courses"),
    path("courses/starten-a1/", views.starten_path, name="starten_path"),
    path("progress/", views.progress, name="progress"),
    path("report/weekly/", views.weekly_report, name="weekly_report"),
    path("report/monthly/", views.monthly_report, name="monthly_report"),
    path("lessons/<slug:slug>/", views.lesson_detail, name="lesson_detail"),
    path("lessons/<slug:slug>/start/", views.lesson_start, name="lesson_start"),
]
