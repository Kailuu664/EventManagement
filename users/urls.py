from django.urls import path
from . import views

app_name = "users"

urlpatterns = [
    path("", views.user_index, name="index"),
    path("create/", views.create_user, name="create_user"),
    path("<int:user_id>/get/", views.get_user_json, name="get_user_json"),
    path("<int:user_id>/edit/", views.edit_user, name="edit_user"),
    path("<int:user_id>/delete/", views.delete_user, name="delete_user"),
]
