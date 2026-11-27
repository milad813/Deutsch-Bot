from django.urls import path

from . import views

app_name = "speaking"

urlpatterns = [
    path("<slug:slug>/", views.task_view, name="task"),
    path("<slug:slug>/submit/", views.submit, name="submit"),
    path("attempt/<uuid:attempt_id>/audio/", views.audio, name="audio"),
    path("attempt/<uuid:attempt_id>/delete/", views.delete, name="delete"),
]
