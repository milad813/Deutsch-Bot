from django.urls import path

from . import views

app_name = "ai"

urlpatterns = [
    path("drill/", views.drill, name="drill"),
    path("roleplay/<slug:lesson_slug>/", views.roleplay, name="roleplay"),
    path("roleplay/<slug:lesson_slug>/reply/", views.roleplay_reply, name="roleplay_reply"),
    path("roleplay/<slug:lesson_slug>/finish/", views.roleplay_finish, name="roleplay_finish"),
]
