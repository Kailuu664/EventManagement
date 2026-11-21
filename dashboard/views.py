from django.shortcuts import render
from events.models import Event
from tickets.models import Registration, CheckIn
from payments.models import Payment
from feedback.models import Feedback
from django.contrib.auth.models import User
from django.utils import timezone
from django.contrib.auth.decorators import login_required

# Create your views here.


@login_required(login_url='login')
def index(request):
    # Total events
    total_events = Event.objects.count()

    # Events happening this month
    upcoming_events = Event.objects.filter(
        date__gte=timezone.now().date()).order_by("date")[:5]

    # Total registrations
    total_registrations = Registration.objects.count()

    # Total users
    total_users = User.objects.count()

    today = timezone.now().date()

    check_ins_today = CheckIn.objects.filter(
        timestamp__date=today).count()

    event_list = []

    for event in upcoming_events:
        reg_count = Registration.objects.filter(event=event).count()
        capacity = event.capacity or 1  # avoid division by zero
        progress = int((reg_count / capacity) * 100)

        event_list.append({
            "obj": event,
            "registrations": reg_count,
            "capacity": capacity,
            "progress": progress,
        })

    context = {
        "total_events": total_events,
        "event_list": event_list,
        "total_registrations": total_registrations,
        "total_users": total_users,
        "check_ins_today": check_ins_today,
        "revenue_today": 48250,
    }

    return render(request, "dashboard/dashboard.html", context)
