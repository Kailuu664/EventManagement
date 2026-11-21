# schedule/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.contrib import messages
from django.db.models import Count
from collections import OrderedDict
from .models import Session, SessionCategory
from events.models import Event
from events.models import Speaker
from .forms import SessionForm
from datetime import date
import json
from django.contrib.auth.decorators import login_required


@login_required(login_url='login')
def index(request):
    # Filters from GET
    event_id = request.GET.get("event")
    category_id = request.GET.get("category")
    date_filter = request.GET.get("date")  # optional yyyy-mm-dd

    sessions_qs = Session.objects.select_related(
        "event", "category").prefetch_related("speakers").all()

    if event_id:
        sessions_qs = sessions_qs.filter(event_id=event_id)
    if category_id:
        sessions_qs = sessions_qs.filter(category_id=category_id)
    if date_filter:
        try:
            sessions_qs = sessions_qs.filter(
                date=date.fromisoformat(date_filter))
        except Exception:
            pass

    # Counts for the top cards: total sessions, keynotes, workshops, events
    total_sessions = Session.objects.count()
    category_count = SessionCategory.objects.count()
    speaker_count = Speaker.objects.count()
    events_count = Event.objects.count()

    # IMPORTANT: show all categories in the chips so selecting one doesn't hide the others
    categories = SessionCategory.objects.all().order_by("name")

    # Events list for event filter
    events = Event.objects.all().order_by("date", "title")

    # Build events_data JSON for client-side autofill (date, capacity, times, location/venue)
    events_data = {}
    for ev in events:
        # safe extraction of date/capacity/location and possible start/end/time fields
        ev_date = getattr(ev, "date", None)
        ev_capacity = getattr(ev, "capacity", None)
        # try multiple possible field names for times and location (robust to model differences)
        ev_start = getattr(ev, "start_time", None)
        ev_end = getattr(ev, "end_time", None)
        ev_time = getattr(ev, "time", None)  # single time field fallback
        ev_location = ev.venue  # this field exists

        # normalize to strings (template expects yyyy-mm-dd for date, HH:MM for times)
        ev_entry = {}
        if ev_date:
            ev_entry["date"] = ev_date.isoformat()
        if ev_capacity is not None:
            ev_entry["capacity"] = ev_capacity
        if ev_start:
            ev_entry["start_time"] = ev_start.strftime("%H:%M")
        if ev_end:
            ev_entry["end_time"] = ev_end.strftime("%H:%M")
        if ev_time and not ev_start:
            # if only a single `time` exists, treat it as start
            ev_entry["start_time"] = ev_time.strftime("%H:%M")
        ev_entry["location"] = ev_location

        events_data[str(ev.id)] = ev_entry

    # Group sessions by date (ordered)
    grouped = OrderedDict()
    for s in sessions_qs.order_by("date", "start_time"):
        grouped.setdefault(s.date, []).append(s)

    # Handle POST (create new session)
    if request.method == "POST":
        form = SessionForm(request.POST)
        if form.is_valid():
            session = form.save()
            messages.success(request, "Session created.")
            # Redirect back to index with filters preserved (so UI keeps its state)
            base = reverse("schedule:index")
            qs = []
            if event_id:
                qs.append(f"event={event_id}")
            if category_id:
                qs.append(f"category={category_id}")
            redirect_url = base + ("?" + "&".join(qs) if qs else "")
            return redirect(redirect_url)
        else:
            messages.error(request, "Please fix the errors in the form.")
    else:
        form = SessionForm()

    context = {
        "grouped_sessions": grouped,
        "total_sessions": total_sessions,
        "category_count": category_count,
        "speaker_count": speaker_count,
        "events_count": events_count,
        "categories": categories,
        "events": events,
        "active_event": int(event_id) if event_id else None,
        "active_category": int(category_id) if category_id else None,
        "form": form,
        # pass events_data json string for safe injection into template
        "events_data": json.dumps(events_data),
    }
    return render(request, "schedule/schedule.html", context)


@login_required(login_url='login')
def edit_session(request, id):
    session = get_object_or_404(Session, id=id)

    if request.method == "POST":
        form = SessionForm(request.POST, instance=session)
        if form.is_valid():
            form.save()
            messages.success(request, "Session updated successfully.")
            return redirect("schedule:index")
    else:
        form = SessionForm(instance=session)

    return render(request, "schedule/edit_schedule.html", {"form": form, "session": session})


@login_required(login_url='login')
def delete_session(request, id):
    session = get_object_or_404(Session, id=id)
    session.delete()
    messages.success(request, "Session deleted.")
    return redirect("schedule:index")
