from django.db import models
from django.conf import settings

# Create your models here.


class Ticket(models.Model):
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('sold', 'Sold'),
        ('cancelled', 'Cancelled'),
    ]

    TICKET_TYPE = [
        ('vip', 'VIP'),
        ('regular', 'Regular'),
        ('student', 'Student'),
        ('early_bird', 'Early Bird'),
    ]

    event = models.ForeignKey('events.Event', on_delete=models.CASCADE)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    ticket_type = models.CharField(max_length=20, choices=TICKET_TYPE)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    qr_code = models.CharField(max_length=255, blank=True)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='available')

    def __str__(self):
        return f"{self.event.title} - {self.ticket_type}"


class Registration(models.Model):
    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
    ]

    REGISTRATION_STATUS = [
        ('confirmed', 'Confirmed'),
        ('pending', 'Pending'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    event = models.ForeignKey(
        'events.Event',
        on_delete=models.CASCADE,
        related_name='registration'
    )

    ticket = models.ForeignKey(
        Ticket,
        on_delete=models.CASCADE
    )

    # NEW FIELD — matches screenshot status tabs
    status = models.CharField(
        max_length=20,
        choices=REGISTRATION_STATUS,
        default='pending'
    )

    # Already exists — keep it
    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default='pending'
    )

    # NEW FIELD — amount paid
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    # NEW FIELD — date of registration
    registration_date = models.DateField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.user.username} registered for {self.event.title}"


class CheckIn(models.Model):
    registration = models.ForeignKey(
        'tickets.Registration', on_delete=models.CASCADE)
    session = models.ForeignKey('schedule.Session', on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('registration', 'session')

    def __str__(self):
        return f"{self.registration.user.username} checked in for {self.session.title}"
