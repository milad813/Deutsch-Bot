from django.urls import path

from . import views

app_name = "mistakes"

urlpatterns = [
    path("", views.list_errors, name="list"),
    path("practice/", views.practice, name="practice"),
    path("<uuid:error_id>/archive/", views.archive, name="archive"),
    path("<uuid:error_id>/ignore/", views.ignore, name="ignore"),
    path("<uuid:error_id>/report/", views.report_label, name="report"),
]
