from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponseBadRequest, HttpResponse
from django.views.decorators.http import require_POST
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
import json
from .models import CheckIn, Registration, Ticket
from schedule.models import Session
from events.models import Event
from django.db.models import Q, Count
from django.contrib.auth.models import User
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.lib.units import inch
from datetime import timedelta
from django.utils import timezone
from django.urls import reverse
from django.db import IntegrityError, transaction
from django.contrib.auth.decorators import login_required

# Create your views here.

User = get_user_model()


@login_required(login_url='login')
def tickets_index(request):

    # --- FILTER HANDLING ---
    status_filter = request.GET.get("status", "all")
    search_query = request.GET.get("q", "")

    tickets = Ticket.objects.select_related("event", "user")

    # Status filtering
    if status_filter != "all":
        tickets = tickets.filter(status=status_filter)

    # Search across attendee, event, ticket id
    if search_query:
        tickets = tickets.filter(
            Q(id__icontains=search_query) |
            Q(user__username__icontains=search_query) |
            Q(user__email__icontains=search_query) |
            Q(event__title__icontains=search_query)
        )

    # Summary counts
    total_tickets = Ticket.objects.count()
    available_count = Ticket.objects.filter(status="available").count()
    sold_count = Ticket.objects.filter(status="sold").count()
    cancelled_count = Ticket.objects.filter(status="cancelled").count()

    # TEMPORARY revenue (you said placeholder)
    revenue = 0

    context = {
        "tickets": tickets,
        "total_tickets": total_tickets,
        "available_count": available_count,
        "sold_count": sold_count,
        "cancelled_count": cancelled_count,
        "revenue": revenue,
        "status_filter": status_filter,
        "search_query": search_query,
    }

    users = User.objects.all()
    events = Event.objects.all()

    context.update({
        "users": users,
        "events": events,
    })

    return render(request, "tickets/tickets.html", context)


@login_required(login_url='login')
def generate_ticket(request):
    if request.method == "POST":
        user_id = request.POST.get("user")
        event_id = request.POST.get("event")
        ticket_type = request.POST.get("ticket_type")

        price_map = {
            "vip": 150,
            "premium": 120,
            "regular": 75,
            "early_bird": 60,
            "student": 40,
        }

        Ticket.objects.create(
            user_id=user_id,
            event_id=event_id,
            ticket_type=ticket_type,
            price=price_map[ticket_type],
            status="available"
        )

    return redirect("tickets:tickets_index")


@login_required(login_url='login')
def export_tickets_pdf(request):

    # --- Apply same filters as the page ---
    status_filter = request.GET.get("status", "all")
    search_query = request.GET.get("q", "")

    tickets = Ticket.objects.select_related("event", "user")

    if status_filter != "all":
        tickets = tickets.filter(status=status_filter)

    if search_query:
        tickets = tickets.filter(
            Q(id__icontains=search_query) |
            Q(user__username__icontains=search_query) |
            Q(user__email__icontains=search_query) |
            Q(event__title__icontains=search_query)
        )

    # --- Create PDF Response ---
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="tickets.pdf"'

    p = canvas.Canvas(response, pagesize=letter)
    width, height = letter

    y = height - 50

    # TITLE
    p.setFont("Helvetica-Bold", 16)
    p.drawString(50, y, "Event Management System - Tickets Export")
    y -= 30

    # TABLE HEADER
    p.setFont("Helvetica-Bold", 10)
    p.drawString(40,  y, "Ticket ID")
    p.drawString(110, y, "Attendee")
    p.drawString(220, y, "Event")
    p.drawString(360, y, "Type")
    p.drawString(420, y, "Price")
    p.drawString(470, y, "Status")

    y -= 18
    p.setLineWidth(0.5)
    p.line(40, y, 560, y)
    y -= 12

    # TABLE ROWS
    p.setFont("Helvetica", 9)

    for t in tickets:
        if y < 50:  # New page if needed
            p.showPage()
            y = height - 50

        attendee = t.user.get_full_name() if t.user else "No user"
        email = t.user.email if t.user else ""

        p.drawString(40,  y, f"TKT-{t.id}")
        p.drawString(110, y, attendee)
        p.drawString(110, y - 10, email)

        p.drawString(220, y, t.event.title)
        p.drawString(360, y, t.ticket_type.capitalize())
        p.drawString(420, y, f"₱{t.price}")
        p.drawString(470, y, t.status.capitalize())

        y -= 30

    p.showPage()
    p.save()
    return response


@login_required(login_url='login')
def ticket_pdf(request, ticket_id):
    ticket = get_object_or_404(
        Ticket.objects.select_related("event", "user"),
        pk=ticket_id
    )

    # ❌ Block download if ticket is NOT sold
    if ticket.status != "sold":
        return HttpResponse("This ticket is not downloadable.", status=403)

    """
    Clean, centered, properly spaced ticket PDF.
    No QR code. Fully printable even if ticket is SOLD.
    """
    ticket = get_object_or_404(
        Ticket.objects.select_related("event", "user"), pk=ticket_id)

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename=\"ticket_{ticket.id}.pdf\"'

    p = canvas.Canvas(response, pagesize=landscape(letter))
    width, height = landscape(letter)

    # Margins + card sizing
    margin = 40
    card_x = margin
    card_y = margin
    card_w = width - margin * 2
    card_h = height - margin * 2

    # Background
    p.setFillColorRGB(0.97, 0.97, 0.97)
    p.roundRect(card_x, card_y, card_w, card_h, 14, fill=1, stroke=0)

    # Top header bar
    header_h = 60
    header_y = card_y + card_h - header_h

    p.setFillColorRGB(0.12, 0.45, 0.95)  # improved blue
    p.roundRect(card_x, header_y, card_w, header_h, 12, fill=1, stroke=0)

    # Title centered perfectly
    p.setFont("Helvetica-Bold", 24)
    p.setFillColor(colors.white)
    title_text = "EVENT TICKET"
    text_width = p.stringWidth(title_text, "Helvetica-Bold", 24)
    p.drawString(card_x + (card_w - text_width) / 2,
                 header_y + header_h / 2 - 10, title_text)

    # Divider line
    p.setStrokeColorRGB(0.85, 0.85, 0.85)
    p.setLineWidth(1)
    p.line(card_x + 12, header_y - 6, card_x + card_w - 12, header_y - 6)

    # Content starts here
    content_top = header_y - 22

    # Columns evenly spaced
    left_x = card_x + 50
    right_x = card_x + card_w / 2 + 20

    # Left Column — Ticket Info
    p.setFillColor(colors.black)
    p.setFont("Helvetica-Bold", 16)
    p.drawString(left_x, content_top, f"Ticket ID: TKT-{ticket.id}")

    p.setFont("Helvetica", 13)
    y = content_top - 30

    attendee = ticket.user.get_full_name() if ticket.user else "N/A"
    email = ticket.user.email if ticket.user else "N/A"

    lines_left = [
        f"Attendee: {attendee}",
        f"Email: {email}",
        "",
        f"Ticket Type: {ticket.ticket_type.capitalize()}",
        f"Price: ₱{ticket.price}",
        f"Status: {ticket.status.capitalize()}",
    ]

    for line in lines_left:
        p.drawString(left_x, y, line)
        y -= 20

    # Right Column — Event Info
    p.setFont("Helvetica-Bold", 16)
    p.drawString(right_x, content_top, f"Event: {ticket.event.title}")

    p.setFont("Helvetica", 13)
    y2 = content_top - 30

    time_str = "-"
    if ticket.event.time:
        try:
            time_str = ticket.event.time.strftime("%I:%M %p")
        except:
            time_str = str(ticket.event.time)

    lines_right = [
        f"Date: {ticket.event.date}",
        f"Time: {time_str}",
        f"Venue: {ticket.event.venue}",
    ]

    for line in lines_right:
        p.drawString(right_x, y2, line)
        y2 -= 20

    # Footer
    p.setFont("Helvetica-Oblique", 9)
    p.setFillColor(colors.grey)
    footer_msg = "Generated by Event Management System"
    p.drawRightString(card_x + card_w - 20, card_y + 12, footer_msg)

    p.showPage()
    p.save()
    return response


@login_required(login_url='login')
def registrations_index(request):
    return render(request, "registration/registration.html")


@login_required(login_url='login')
def api_users(request):
    """Return list of users (id, username, email)."""
    users = User.objects.all().order_by('username').values('id', 'username', 'email')
    return JsonResponse(list(users), safe=False)


@login_required(login_url='login')
def api_user_tickets(request):
    """
    Return tickets for a user that are 'valid' for registration.
    Per spec: only tickets that belong to user and represent confirmed/sold payments.
    We'll interpret as Ticket.status == 'sold'.
    """
    user_id = request.GET.get('user_id')
    if not user_id:
        return JsonResponse([], safe=False)
    tickets = Ticket.objects.filter(
        user_id=user_id, status='sold').select_related('event')
    result = []
    for t in tickets:
        result.append({
            'id': t.id,
            'event_id': t.event.id,
            'event_title': t.event.title,
            'event_date': t.event.date.isoformat(),
            'ticket_type': t.ticket_type,
            'price': str(t.price),
        })
    return JsonResponse(result, safe=False)


@login_required(login_url='login')
def api_registrations_list(request):
    regs = Registration.objects.select_related(
        'user', 'event', 'ticket').order_by('-registration_date')
    data = []
    for r in regs:
        data.append({
            'id': r.id,
            'user_username': r.user.username,
            'user_email': r.user.email,
            'event_title': r.event.title,
            'event_date': r.event.date.isoformat(),
            'ticket_type': r.ticket.ticket_type if r.ticket else '',
            'status': r.status,
            'amount': str(r.amount),
            'registration_date': r.registration_date.isoformat(),
        })
    return JsonResponse(data, safe=False)


@login_required(login_url='login')
@require_POST
def api_create_registration(request):
    """
    Expected JSON payload: { user_id, ticket_id, amount }
    Validations:
      - ticket exists, belongs to user, status == 'sold'
      - ticket event is set -> event field is taken from ticket.event
      - ensure no duplicate registration for same ticket (optional)
    """
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except json.JSONDecodeError:
        return HttpResponseBadRequest("Invalid JSON")

    user_id = payload.get('user_id')
    ticket_id = payload.get('ticket_id')
    amount = payload.get('amount')

    if not user_id or not ticket_id:
        return JsonResponse({'error': 'user_id and ticket_id are required'}, status=400)

    try:
        ticket = Ticket.objects.select_related(
            'event', 'user').get(id=ticket_id)
    except Ticket.DoesNotExist:
        return JsonResponse({'error': 'Ticket does not exist'}, status=404)

    # validation: ticket belongs to selected user
    if not ticket.user or str(ticket.user.id) != str(user_id):
        return JsonResponse({'error': 'Ticket does not belong to selected user'}, status=400)

    # validation: ticket status must be 'sold'
    if ticket.status != 'sold':
        return JsonResponse({'error': 'Ticket is not in a valid sold/confirmed state'}, status=400)

    # avoid duplicate registration for same ticket
    if Registration.objects.filter(ticket=ticket).exists():
        return JsonResponse({'error': 'This ticket is already registered'}, status=400)

    # create registration
    reg = Registration.objects.create(
        user=ticket.user,
        event=ticket.event,
        ticket=ticket,
        amount=amount or ticket.price,
        # or 'pending' depending on your flow; screenshot shows 'confirmed' often
        status='confirmed',
        payment_status='paid'  # assume paid since ticket.status == 'sold'
    )
    return JsonResponse({'success': True, 'id': reg.id})


@login_required(login_url='login')
def check_in_dashboard(request):
    now = timezone.localtime()
    one_hour_ago = now - timezone.timedelta(hours=1)
    today = now.date()

    # Stats
    total_checkins = CheckIn.objects.count()
    recent_last_hour = CheckIn.objects.filter(
        timestamp__gte=one_hour_ago).count()
    unique_attendees = CheckIn.objects.values(
        "registration__user").distinct().count()

    # Logs
    recent_logs = CheckIn.objects.select_related(
        "registration__user", "registration__ticket", "session"
    ).order_by("-timestamp")[:50]

    # Session dropdown logic
    upcoming_sessions = Session.objects.filter(
        date=today,
        start_time__gt=now.time()
    ).order_by("date", "start_time")

    if not upcoming_sessions.exists():
        upcoming_sessions = Session.objects.filter(
            date__gt=today
        ).order_by("date", "start_time")

    if not upcoming_sessions.exists():
        upcoming_sessions = Session.objects.all().order_by("date", "start_time")

    # Session attendance sidebar
    session_attendance = []
    for s in upcoming_sessions:
        checked = CheckIn.objects.filter(session=s).count()
        capacity = s.capacity or 0
        percent = int((checked / capacity) * 100) if capacity > 0 else 0
        session_attendance.append({
            "session": s,
            "checked": checked,
            "percent": percent,
            "is_active": False,
        })

    return render(request, "check-in/check-in.html", {
        "total_checkins": total_checkins,
        "recent_last_hour": recent_last_hour,
        "unique_attendees": unique_attendees,
        "recent_logs": recent_logs,
        "upcoming_sessions": upcoming_sessions,
        "session_attendance": session_attendance,
    })


@login_required(login_url='login')
def check_in_manual(request):
    if request.method != "POST":
        return redirect(reverse("tickets:check_in_index"))

    ticket_input = request.POST.get("ticket_id", "").strip()
    session_id = request.POST.get("session_id")

    # --- Parse ticket input (allow formats like "TKT-1" or just "1") ---
    if not ticket_input:
        messages.error(request, "Please enter a ticket ID.")
        return redirect(reverse("tickets:check_in_index"))

    if ticket_input.upper().startswith("TKT-"):
        try:
            numeric_id = int(ticket_input.split("TKT-")[1])
        except ValueError:
            messages.error(
                request, "Invalid ticket format (expected TKT-<number>).")
            return redirect(reverse("tickets:check_in_index"))
    else:
        try:
            numeric_id = int(ticket_input)
        except ValueError:
            messages.error(
                request, "Invalid ticket ID. Use numeric ID or TKT-<number>.")
            return redirect(reverse("tickets:check_in_index"))

    # --- Fetch ticket ---
    try:
        ticket = Ticket.objects.get(pk=numeric_id)
    except Ticket.DoesNotExist:
        messages.error(request, f"Ticket '{ticket_input}' not found.")
        return redirect(reverse("tickets:check_in_index"))

    # --- Fetch registration(s) for this ticket ---
    regs_qs = Registration.objects.filter(
        ticket=ticket).order_by("-id")  # newest-first
    if not regs_qs.exists():
        messages.error(request, "No registration found for this ticket.")
        return redirect(reverse("tickets:check_in_index"))

    # If there are multiple registrations, pick the most recent but warn the operator.
    registration = regs_qs.first()
    if regs_qs.count() > 1:
        messages.warning(
            request,
            f"Multiple registrations found for ticket {ticket_input} — using the most recent one (id={registration.id})."
        )

    # --- Determine session ---
    session = None
    if session_id:
        # If operator selected a session, use it (defensive: use filter().first() instead of get())
        try:
            # allow numeric or string, but ensure int conversion where appropriate
            session_obj = Session.objects.filter(pk=session_id).first()
            if not session_obj:
                messages.error(request, "Selected session not found.")
                return redirect(reverse("tickets:check_in_index"))
            session = session_obj
        except Exception:
            messages.error(request, "Error locating selected session.")
            return redirect(reverse("tickets:check_in_index"))
    else:
        # Operator didn't choose — try to auto-select the next upcoming session for the ticket's event
        now = timezone.localtime()
        today = now.date()
        # Prefer sessions today later than now, then future sessions
        next_session = (
            Session.objects.filter(
                event=ticket.event, date=today, start_time__gt=now.time())
            .order_by("date", "start_time")
            .first()
        )
        if not next_session:
            next_session = (
                Session.objects.filter(event=ticket.event, date__gt=today)
                .order_by("date", "start_time")
                .first()
            )
        if next_session:
            session = next_session
            messages.info(
                request, f"Auto-selected session: {session.title} ({session.date} {session.start_time}).")
        else:
            messages.error(
                request, "No upcoming session found for this ticket's event — please select a session.")
            return redirect(reverse("tickets:check_in_index"))

    # --- Prevent duplicate check-in for same registration+session ---
    exists = CheckIn.objects.filter(
        registration=registration, session=session).exists()
    if exists:
        messages.error(
            request, f"Ticket {ticket_input} is already checked in for session '{session.title}'.")
        return redirect(reverse("tickets:check_in_index"))

    # Optional: prevent multiple check-ins in same day (uncomment if desired)
    # today_date = timezone.localdate()
    # if CheckIn.objects.filter(registration=registration, timestamp__date=today_date).exists():
    #     messages.error(request, f"Ticket {ticket_input} has already been checked in today.")
    #     return redirect(reverse("tickets:check_in_index"))

    # --- Create check-in safely (handle race conditions / integrity errors) ---
    try:
        with transaction.atomic():
            checkin = CheckIn.objects.create(
                registration=registration, session=session)
    except IntegrityError:
        # In case of race condition or unique constraint violation
        messages.error(
            request, "This ticket was just checked in (concurrent request).")
        return redirect(reverse("tickets:check_in_index"))
    except Exception as exc:
        messages.error(request, "Failed to create check-in. Contact admin.")
        return redirect(reverse("tickets:check_in_index"))

    messages.success(
        request, f"Successfully checked in ticket {ticket_input} for session '{session.title}'.")
    return redirect(reverse("tickets:check_in_index"))


@login_required(login_url='login')
def api_sessions_by_event(request, event_id):
    now = timezone.localtime()
    today = now.date()

    sessions = Session.objects.filter(event_id=event_id)

    # Prefer today after now
    qs = sessions.filter(date=today, start_time__gt=now.time()
                         ).order_by("date", "start_time")

    # If none today, look at future dates
    if not qs.exists():
        qs = sessions.filter(date__gt=today).order_by("date", "start_time")

    # If still none, fallback to all sessions for the event
    if not qs.exists():
        qs = sessions.order_by("date", "start_time")

    data = [
        {
            "id": s.id,
            "title": s.title,
            "time": s.start_time.strftime("%H:%M"),
            "date": str(s.date)
        }
        for s in qs
    ]

    return JsonResponse(data, safe=False)


@login_required(login_url='login')
def api_ticket_event(request):
    ticket_input = request.GET.get("ticket_id", "").strip()

    # Parse TKT-xxx format
    if ticket_input.upper().startswith("TKT-"):
        try:
            numeric_id = int(ticket_input.split("TKT-")[1])
        except:
            return JsonResponse({"error": "invalid"}, status=400)
    else:
        try:
            numeric_id = int(ticket_input)
        except:
            return JsonResponse({"error": "invalid"}, status=400)

    ticket = Ticket.objects.filter(pk=numeric_id).first()
    if not ticket:
        return JsonResponse({"error": "not_found"}, status=404)

    return JsonResponse({"event_id": ticket.event_id})
