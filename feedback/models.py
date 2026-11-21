from django.db import models
from events.models import Event
from django.contrib.auth.models import User

# Create your models here.


class Feedback(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.PositiveIntegerField()  # 1–5
    comments = models.TextField()
    date_submitted = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"Feedback by {self.user.username} on {self.event.title}"
