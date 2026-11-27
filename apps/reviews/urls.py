from django.urls import path

from . import views

app_name = "reviews"

urlpatterns = [
    path("", views.queue, name="queue"),
    path("start/", views.start, name="start"),
    path("cards/<uuid:card_id>/known/", views.card_known, name="card_known"),
    path("cards/<uuid:card_id>/reset/", views.card_reset, name="card_reset"),
]
