from django.urls import path

from . import views

app_name = "content"

urlpatterns = [
    path("", views.vocabulary, name="vocabulary"),
    path("<uuid:entry_id>/known/", views.entry_known, name="entry_known"),
    path("<uuid:entry_id>/reset/", views.entry_reset, name="entry_reset"),
    path("manage/", views.manage_list, name="manage_list"),
    path("manage/new/", views.entry_form, name="entry_new"),
    path("manage/<uuid:entry_id>/edit/", views.entry_form, name="entry_edit"),
    path("manage/<uuid:entry_id>/hide/", views.hide_entry, name="entry_hide"),
    path("manage/import/", views.import_csv, name="import_csv"),
    path("manage/import/confirm/", views.import_confirm, name="import_confirm"),
    path("manage/export/", views.export_csv, name="export_csv"),
    path("chapters/<uuid:chapter_id>/review/", views.chapter_review, name="chapter_review"),
]
