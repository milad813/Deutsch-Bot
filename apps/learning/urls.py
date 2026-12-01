from django.urls import path

from . import views

app_name = "learning"

urlpatterns = [
    path("starten/goethe-sample/", views.goethe_sample, name="goethe_sample"),
    path("starten/exam/", views.a1_exam_start, name="a1_exam"),
    path("starten/exam/<uuid:run_id>/", views.exam_result, name="exam_result"),
    path("starten/exam/<uuid:run_id>/writing/", views.exam_writing, name="exam_writing"),
    path("starten/check/", views.l1_l4_check_start, name="l1_l4_check"),
    path("starten/<str:level>/exam/", views.a1_exam_start, name="course_exam"),
    path("starten/<str:level>/check/", views.l1_l4_check_start, name="course_check"),
    path("starten/<slug:slug>/night/<int:night_number>/", views.start_night, name="start_night"),
    path("starten/<slug:slug>/night/<int:night_number>/practice/", views.extra_practice, name="extra_practice"),
    path("homework/<slug:slug>/<int:night_number>/", views.homework, name="homework"),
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
    path("sessions/<uuid:session_id>/exam/expire/", views.exam_expire, name="exam_expire"),
]
