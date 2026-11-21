from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):

    ROLE_CHOICES = [
        ("user", "User"),
        ("staff", "Staff"),
        ("organizer", "Organizer"),
        ("admin", "Admin"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="user"
    )

    contact = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    # Active/Inactive (same as Django's is_active)
    status = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        """Auto-assign staff access based on role."""
        # Admin & Organizer & Staff → automatically staff
        if self.role in ("admin", "organizer", "staff"):
            self.user.is_staff = True
        else:
            self.user.is_staff = False

        # Admin → also superuser
        if self.role == "admin":
            self.user.is_superuser = True
        else:
            # Only drop superuser if not admin
            if not self.user.is_superuser:
                self.user.is_superuser = False

        # Sync is_active with status
        self.user.is_active = self.status

        self.user.save()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username} Profile"
