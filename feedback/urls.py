from django.urls import path
from django.http import HttpResponse

app_name = "feedback"


def placeholder(request):
    return HttpResponse("Feedback OK")


urlpatterns = [
    path("", placeholder, name="list"),
    path("<int:event_id>/", placeholder, name="event_feedback"),
]
