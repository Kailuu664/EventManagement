from django.urls import path
from django.http import HttpResponse
from . import views

app_name = "tickets"


def placeholder(request):
    return HttpResponse("Tickets OK")


urlpatterns = [
    path("", views.tickets_index, name="tickets_index"),
    path("scan/", placeholder, name="scan"),  # QR scanning page
    path("generate/", views.generate_ticket, name="generate_ticket"),
    path("export/pdf/", views.export_tickets_pdf, name="export_tickets_pdf"),
    path("pdf/<int:ticket_id>/", views.ticket_pdf, name="ticket_pdf"),


    path("registrations/", views.registrations_index, name="registrations_index"),
    # API endpoints
    path("api/users/", views.api_users, name="api_users"),
    path("api/user_tickets/", views.api_user_tickets, name="api_user_tickets"),
    path("api/registrations/", views.api_registrations_list,
         name="api_registrations_list"),
    path("api/create_registration/", views.api_create_registration,
         name="api_create_registration"),

    path('check-in/', views.check_in_dashboard, name='check_in_index'),
    path('check-in/manual/', views.check_in_manual, name='check_in_manual'),
    path("api/sessions/<int:event_id>/",
         views.api_sessions_by_event, name="api_sessions"),
    path("api/ticket-event/", views.api_ticket_event, name="api_ticket_event"),
]
