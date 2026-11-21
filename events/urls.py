from django.urls import path
from django.http import HttpResponse
from . import views

app_name = "events"


def placeholder(request):
    return HttpResponse("Events OK")


urlpatterns = [
    path("", views.event_index, name="event_index"),               # Event list
    path("<int:event_id>/view/", views.event_view, name="event_view"),
    path("<int:event_id>/edit/", views.event_edit, name="event_edit"),
    path("<int:event_id>/delete/", views.event_delete, name="event_delete"),

    # speakers
    path('speakers/', views.speaker_index, name='speaker_index'),
    path('speakers/create/', views.speaker_create, name='speaker_create'),
    path('speakers/<int:pk>/edit/', views.speaker_edit, name='speaker_edit'),
    path('speakers/<int:pk>/delete/', views.speaker_delete, name='speaker_delete'),
]
