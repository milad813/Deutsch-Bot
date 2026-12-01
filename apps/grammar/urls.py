from django.urls import path

from . import views

app_name = "grammar"

urlpatterns = [
    path("", views.index, name="index"),
    path("level/<str:level>/", views.index, name="level_index"),
    path("notes/<slug:slug>/", views.legacy_note, name="legacy_note"),
    path("<slug:slug>/", views.detail, name="detail"),
]
