from django.urls import path
from . import views

app_name = "payments"

urlpatterns = [
    path("", views.payment_dashboard, name="index"),
    path("add/", views.add_transaction, name="add_transaction"),
    path("get-user-tickets/<int:user_id>/",
         views.get_user_tickets, name="get_user_tickets"),

    # AJAX endpoints
    path("promo/toggle/<int:promo_id>/",
         views.toggle_promo_status, name="toggle_promo"),

    # create promo code
    path("promo/create/", views.create_promo_code, name="create_promo"),

    # PDFs
    path("invoice/<int:payment_id>/", views.generate_invoice_pdf, name="invoice"),
    path("export-report/", views.export_payments_pdf, name="export_report"),
]
