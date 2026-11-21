# payments/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponse
from django.db.models import Q, Sum
from decimal import Decimal
from .models import Payment, PromoCode
from tickets.models import Ticket
from django.template.loader import render_to_string
from xhtml2pdf import pisa
import io
from django.contrib import messages
from django.contrib.auth import get_user_model
from events.models import Event
from django.contrib.auth.decorators import login_required


@login_required(login_url='login')
def payment_dashboard(request):
    search_query = request.GET.get("search", "")
    filter_status = request.GET.get("status", "all")

    payments = Payment.objects.all().select_related(
        "user", "event", "ticket", "promo_code")

    # Search
    if search_query:
        payments = payments.filter(
            Q(user__username__icontains=search_query) |
            Q(event__title__icontains=search_query) |
            Q(ticket__ticket_type__icontains=search_query) |
            Q(method__icontains=search_query)
        )

    # Filter tabs
    if filter_status != "all":
        payments = payments.filter(status=filter_status.capitalize())

    # Summary boxes
    revenue = Payment.objects.filter(status="completed").aggregate(
        Sum("amount"))["amount__sum"] or 0
    total_transactions = Payment.objects.count()
    total_completed = Payment.objects.filter(status="completed").count()
    total_pending = Payment.objects.filter(status="pending").count()

    # refunded = cancelled + refunded
    refunded_amount = Payment.objects.filter(
        Q(status="refunded") | Q(status="cancelled")
    ).aggregate(Sum("amount"))["amount__sum"] or 0

    promo_codes = PromoCode.objects.all()

    context = {
        "payments": payments,
        "revenue": revenue,
        "total_transactions": total_transactions,
        "total_completed": total_completed,
        "total_pending": total_pending,
        "refunded_amount": refunded_amount,
        "promo_codes": PromoCode.objects.all(),
        "users": get_user_model().objects.all(),
        "events": Event.objects.all(),
        "tickets": Ticket.objects.all(),
        "search_query": search_query,
        "filter_status": filter_status,
    }

    return render(request, "payments/payments.html", context)


# Toggle promo active status


@login_required(login_url='login')
def toggle_promo_status(request, promo_id):
    try:
        promo = PromoCode.objects.get(id=promo_id)
        promo.active = not promo.active
        promo.save()

        return JsonResponse({"success": True, "active": promo.active})

    except PromoCode.DoesNotExist:
        return JsonResponse({"success": False, "error": "Promo code not found."})


# Create promo code


@login_required(login_url='login')
def create_promo_code(request):
    if request.method == "POST":
        code = request.POST.get("code", "").strip().upper()
        discount = request.POST.get("discount_percent")

        # Validation
        if not code:
            messages.error(request, "Promo code cannot be empty.")
            return redirect("payments:index")

        if PromoCode.objects.filter(code=code).exists():
            messages.error(request, "Promo code already exists.")
            return redirect("payments:index")

        if not discount.isdigit():
            messages.error(request, "Discount must be a valid number.")
            return redirect("payments:index")

        discount = int(discount)
        if discount < 1 or discount > 100:
            messages.error(
                request, "Discount percent must be between 1 and 100.")
            return redirect("payments:index")

        # Create promo code
        PromoCode.objects.create(
            code=code,
            discount_percent=discount,
            active=True
        )

        messages.success(request, f"Promo code '{code}' created successfully.")
        return redirect("payments:index")

    messages.error(request, "Invalid request.")
    return redirect("payments:index")


# PDF: SINGLE INVOICE

@login_required(login_url='login')
def generate_invoice_pdf(request, payment_id):
    try:
        payment = Payment.objects.get(id=payment_id, status="completed")
    except Payment.DoesNotExist:
        messages.error(request, "Invoice not available for this payment.")
        return redirect("payments:index")

    html = render_to_string(
        "payments/includes/invoice_template.html", {"payment": payment})

    try:
        response = HttpResponse(content_type="application/pdf")
        response["Content-Disposition"] = f"attachment; filename=invoice_{payment.id}.pdf"
        pisa_status = pisa.CreatePDF(html, dest=response)

        if pisa_status.err:
            messages.error(request, "Failed to generate invoice PDF.")
            return redirect("payments:index")

        return response

    except Exception:
        messages.error(request, "Unexpected error generating invoice.")
        return redirect("payments:index")


# PDF: EXPORT FULL REPORT

@login_required(login_url='login')
def export_payments_pdf(request):
    payments = Payment.objects.all()

    html = render_to_string("payments/includes/export_report_template.html", {
        "payments": payments
    })

    try:
        response = HttpResponse(content_type="application/pdf")
        response["Content-Disposition"] = "attachment; filename=payments_report.pdf"
        pisa_status = pisa.CreatePDF(html, dest=response)

        if pisa_status.err:
            messages.error(request, "Failed to export payments report.")
            return redirect("payments:index")

        return response

    except Exception:
        messages.error(request, "Unexpected error exporting report.")
        return redirect("payments:index")


@login_required(login_url='login')
def add_transaction(request):
    if request.method == "POST":

        user = get_object_or_404(get_user_model(), id=request.POST.get("user"))
        ticket = get_object_or_404(Ticket, id=request.POST.get("ticket"))

        # Event comes from ticket
        event = ticket.event

        # Ensure ticket is available
        if ticket.status != "available":
            messages.error(
                request, "This ticket is already sold or unavailable.")
            return redirect("payments:index")

        # Optional promo code
        promo = None
        promo_id = request.POST.get("promo_code")
        if promo_id:
            promo = PromoCode.objects.filter(id=promo_id, active=True).first()
            if not promo:
                messages.error(request, "Invalid or inactive promo code.")
                return redirect("payments:index")

        # Create payment
        payment = Payment.objects.create(
            user=user,
            event=event,
            ticket=ticket,
            original_amount=ticket.price,
            amount=ticket.price,
            method=request.POST.get("method"),
            status=request.POST.get("status"),
            promo_code=promo,
        )

        # Assign ticket to user & update status
        ticket.user = user
        if payment.status == "completed":
            ticket.status = "sold"
        elif payment.status in ["cancelled", "refunded"]:
            ticket.status = "cancelled"
        ticket.save()

        messages.success(
            request, f"Transaction #{payment.id} created successfully.")
        return redirect("payments:index")

    messages.error(request, "Invalid request.")
    return redirect("payments:index")


@login_required(login_url='login')
def get_user_tickets(request, user_id):
    tickets = Ticket.objects.filter(user_id=user_id, status="available")
    data = []

    for t in tickets:
        data.append({
            "id": t.id,
            "label": f"{t.event.title} — {t.ticket_type.capitalize()} (₱{t.price})",
            "event": t.event.title,
            "event_id": t.event.id,
            "price": t.price,
        })

    return JsonResponse({"tickets": data})
