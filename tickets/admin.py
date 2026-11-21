from django.contrib import admin
from .models import Ticket, Registration, CheckIn

# Register your models here.


admin.site.register(Ticket)
admin.site.register(Registration)
admin.site.register(CheckIn)
