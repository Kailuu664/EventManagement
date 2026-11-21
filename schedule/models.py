from django.db import models
from events.models import Event, Speaker

# Create your models here.


class SessionCategory(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


class Session(models.Model):
    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name="sessions")
    category = models.ForeignKey(
        SessionCategory, on_delete=models.SET_NULL, null=True)

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()

    location = models.CharField(max_length=255)
    capacity = models.PositiveIntegerField(default=0)

    speakers = models.ManyToManyField(Speaker, related_name="sessions")

    def __str__(self):
        return f"{self.title} ({self.event.title})"
