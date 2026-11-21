from django.contrib import admin
from .models import Session, SessionCategory


@admin.register(SessionCategory)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ("title", "event", "date",
                    "start_time", "end_time", "category")
    list_filter = ("event", "category", "date")
    search_fields = ("title", "description")
    filter_horizontal = ("speakers",)
