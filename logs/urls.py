from django.urls import path
from django.http import HttpResponse

app_name = "logs"


def placeholder(request):
    return HttpResponse("Logs OK")


urlpatterns = [
    path("", placeholder, name="list"),
]
