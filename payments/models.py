from django.db import models
from django.conf import settings
from decimal import Decimal


class Payment(models.Model):
    METHOD_CHOICES = [
        ('credit_card', 'Credit Card'),
        ('paypal', 'PayPal'),
        ('gcash', 'GCash'),
        ('bank', 'Bank Transfer'),
    ]

    STATUS_CHOICES = [
        ('completed', 'Completed'),
        ('pending', 'Pending'),
        ('refunded', 'Refunded'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL,
                             on_delete=models.CASCADE)

    event = models.ForeignKey('events.Event', on_delete=models.CASCADE)

    ticket = models.ForeignKey(
        'tickets.Ticket',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    amount = models.DecimalField(max_digits=10, decimal_places=2)
    original_amount = models.DecimalField(
        max_digits=10, decimal_places=2, default=0)

    method = models.CharField(max_length=20, choices=METHOD_CHOICES)

    transaction_date = models.DateTimeField(auto_now_add=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES)

    promo_code = models.ForeignKey(
        'PromoCode',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def __str__(self):
        return f"Payment #{self.id} - {self.status}"

    def save(self, *args, **kwargs):
        # Always store original amount
        if self.original_amount == 0:
            self.original_amount = self.amount

        # Apply promo code discount automatically
        if self.promo_code:
            discount = Decimal(self.promo_code.discount_percent) / Decimal(100)
            discounted = self.original_amount - \
                (self.original_amount * discount)
            self.amount = discounted.quantize(Decimal("0.01"))
        else:
            self.amount = Decimal(self.original_amount)

        # Ticket status logic
        if self.ticket:
            if self.status == "completed":
                self.ticket.status = "sold"
                self.ticket.user = self.user
                self.ticket.save()

            elif self.status in ["refunded", "cancelled"]:
                self.ticket.status = "cancelled"
                self.ticket.save()

        super().save(*args, **kwargs)


class PromoCode(models.Model):
    code = models.CharField(max_length=50, unique=True)
    discount_percent = models.PositiveIntegerField(default=0)  # e.g. 15 = 15%
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.code} ({self.discount_percent}% off)"
