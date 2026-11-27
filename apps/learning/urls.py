from django.urls import path

from . import views

app_name = "learning"

urlpatterns = [
    path("starten/exam/", views.a1_exam_start, name="a1_exam"),
    path("starten/<slug:slug>/night/<int:night_number>/", views.start_night, name="start_night"),
    path("sessions/<uuid:session_id>/", views.runner, name="runner"),
    path("sessions/<uuid:session_id>/present/<int:order>/", views.present, name="present"),
    path("sessions/<uuid:session_id>/submit/<int:order>/", views.submit, name="submit"),
    path("sessions/<uuid:session_id>/hint/<int:order>/", views.hint, name="hint"),
    path("sessions/<uuid:session_id>/observe/<int:order>/", views.observe, name="observe"),
    path("sessions/<uuid:session_id>/unavailable/<int:order>/", views.unavailable, name="unavailable"),
    path("sessions/<uuid:session_id>/advance/", views.advance, name="advance"),
    path("sessions/<uuid:session_id>/pause/", views.pause, name="pause"),
    path("sessions/<uuid:session_id>/resume/", views.resume, name="resume"),
    path("sessions/<uuid:session_id>/cancel/", views.cancel, name="cancel"),
    path("sessions/<uuid:session_id>/finish/", views.finish, name="finish"),
]
