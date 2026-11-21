from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from django.db.models import Q, Count
from schedule.models import Session
from .models import Event, Speaker, ExpertiseTag, Event
from tickets.models import Registration
from datetime import date
from .forms import SpeakerForm
from schedule.models import Session
from django.contrib.auth.decorators import login_required


@login_required(login_url='login')
def event_index(request):
    search = request.GET.get("search", "")
    event_type = request.GET.get("type", "all")

    events = Event.objects.all().annotate(
        registered=Count('registration')
    )

    # FILTER TYPE
    if event_type != "all":
        events = events.filter(event_type=event_type)

    # SEARCH FILTER
    if search:
        events = events.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search) |
            Q(venue__icontains=search)
        )

    # CREATE EVENT (modal)
    if request.method == "POST":
        Event.objects.create(
            organizer=request.user,
            title=request.POST["title"],
            description=request.POST["description"],
            date=request.POST["date"],
            time=request.POST.get("time"),
            venue=request.POST["venue"],
            capacity=request.POST["capacity"],
            event_type=request.POST["event_type"],
        )
        return redirect("events:event_index")

    event_list = []

    for e in events:
        registered = e.registered
        capacity = e.capacity
        progress = (registered / capacity) * 100 if capacity > 0 else 0

        event_list.append({
            "obj": e,
            "registered": registered,
            "capacity": capacity,
            "progress": round(progress, 1),
        })

    return render(request, "events/events.html", {
        "events": event_list,
        "event_type": event_type,
        "search_query": search,
        "today": date.today(),
    })


@login_required(login_url='login')
def event_view(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    registrations = Registration.objects.filter(event=event)
    return render(request, "events/view_event.html", {
        "event": event,
        "registrations": registrations
    })


@login_required(login_url='login')
def event_edit(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    if request.method == "POST":
        event.title = request.POST["title"]
        event.description = request.POST["description"]
        event.date = request.POST["date"]
        event.time = request.POST.get("time")
        event.venue = request.POST["venue"]
        event.capacity = request.POST["capacity"]
        event.event_type = request.POST["event_type"]
        event.save()
        return redirect("events:event_index")

    return render(request, "events/edit_event.html", {"event": event})


@login_required(login_url='login')
def event_delete(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    event.delete()
    return redirect("events:event_index")


@login_required(login_url='login')
def speaker_index(request):
    q = request.GET.get('q', '').strip()
    sessions = Session.objects.select_related("event").all()

    # Count ALL speakers (not filtered)
    total_speakers = Speaker.objects.count()

    # Start with all speakers for display/search
    speakers = Speaker.objects.prefetch_related(
        'expertise',
        'sessions__event'
    ).order_by('name')

    speakers = speakers.annotate(session_count=Count("sessions"))

    # Apply search filter
    if q:
        speakers = speakers.filter(
            Q(name__icontains=q) |
            Q(bio__icontains=q) |
            Q(expertise__name__icontains=q)
        ).distinct()

    # Pagination
    paginator = Paginator(speakers, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    events = Event.objects.all()
    expertise_tags = ExpertiseTag.objects.all()
    form = SpeakerForm()

    return render(request, 'speakers/speakers.html', {
        'speakers': page_obj,
        'form': form,
        'events': events,
        'expertise_tags': expertise_tags,
        'q': q,
        'total_speakers': total_speakers,
        'sessions': sessions,
    })


@login_required(login_url='login')
@require_POST
def speaker_create(request):
    form = SpeakerForm(request.POST)
    if form.is_valid():
        speaker = form.save()
        # Return JSON data for immediate UI update
        data = {
            'id': speaker.id,
            'name': speaker.name,
            'bio': speaker.bio[:200],
            'expertise': [t.name for t in speaker.expertise.all()],
        }
        sessions = request.POST.getlist("sessions")
        speaker.sessions.set(sessions)
        return JsonResponse({'ok': True, 'speaker': data})
    else:
        return JsonResponse({'ok': False, 'errors': form.errors}, status=400)


@login_required(login_url='login')
def speaker_edit(request, pk):
    speaker = get_object_or_404(Speaker, pk=pk)

    if request.method == 'POST':
        form = SpeakerForm(request.POST, instance=speaker)
        sessions = request.POST.getlist("sessions")

        if form.is_valid():
            speaker = form.save()
            speaker.sessions.set(sessions)  # MANUAL SAVE
            return redirect('events:speaker_index')
    else:
        form = SpeakerForm(instance=speaker)

    return render(request, 'speakers/speaker_edit.html', {
        'form': form,
        'speaker': speaker,
        'all_sessions': Session.objects.all(),  # you must pass this
    })


@login_required(login_url='login')
@require_POST
def speaker_delete(request, pk):
    speaker = get_object_or_404(Speaker, pk=pk)
    # Basic safety: maybe check permissions here (omitted)
    speaker.delete()
    return JsonResponse({'ok': True})
