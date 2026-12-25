from django.urls import path

from . import views

app_name = "placement"

urlpatterns = [
    path("", views.test, name="test"),
    path("result/<uuid:result_id>/", views.result, name="result"),
    path("result/<uuid:result_id>/accept/", views.accept, name="accept"),
]
