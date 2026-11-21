from django.urls import path
from . import views

app_name = "schedule"


urlpatterns = [
    path("", views.index, name="index"),
    path("<int:id>/edit/", views.edit_session, name="edit"),
    path("<int:id>/delete/", views.delete_session, name="delete"),
]
