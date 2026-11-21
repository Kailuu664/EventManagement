from django.db import models
from django.contrib.auth.models import User

# Create your models here.


class Event(models.Model):
    EVENT_TYPES = [
        ('conference', 'Conference'),
        ('workshop', 'Workshop'),
        ('seminar', 'Seminar'),
        ('webinar', 'Webinar'),
        ('meetup', 'Meetup'),
        ('other', 'Other'),
    ]

    organizer = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateField()
    time = models.TimeField(null=True, blank=True)
    venue = models.CharField(max_length=200)
    capacity = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    event_type = models.CharField(
        max_length=20, choices=EVENT_TYPES, default='other')

    def __str__(self):
        return self.title


class ExpertiseTag(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


class Speaker(models.Model):
    name = models.CharField(max_length=200)
    bio = models.TextField()
    contact = models.CharField(max_length=50)
    expertise = models.ManyToManyField(ExpertiseTag, blank=True)

    def __str__(self):
        return self.name
