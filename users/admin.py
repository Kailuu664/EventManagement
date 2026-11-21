from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "role", "contact", "status")
    search_fields = ("user__username", "user__email", "contact")
    list_filter = ("role", "status")
