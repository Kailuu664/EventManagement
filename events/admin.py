from django.contrib import admin
from .models import Event, Speaker, ExpertiseTag

# Register your models here.


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'event_type', 'date', 'venue', 'capacity')
    list_filter = ('event_type', 'date')
    search_fields = ('title', 'venue')


admin.site.register(Speaker)
admin.site.register(ExpertiseTag)
