from django.contrib import admin
from .models import Payment, PromoCode


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "event",
        "ticket_display",
        "amount",
        "status",
        "method",
        "transaction_date",
        "promo_code_display",
        "discount_applied",     # <-- Correct place
    )

    list_filter = ("status", "method", "transaction_date", "promo_code")
    search_fields = ("user__username", "event__title",
                     "ticket__ticket_type", "method")
    ordering = ("-transaction_date",)
    readonly_fields = ("transaction_date", "amount", "original_amount")

    def ticket_display(self, obj):
        if obj.ticket:
            return f"{obj.ticket.ticket_type.capitalize()} (#{obj.ticket.id})"
        return "—"
    ticket_display.short_description = "Ticket"

    def promo_code_display(self, obj):
        if obj.promo_code:
            return f"{obj.promo_code.code} ({obj.promo_code.discount_percent}%)"
        return "—"
    promo_code_display.short_description = "Promo Code"

    def discount_applied(self, obj):
        if obj.promo_code:
            return f"{obj.promo_code.discount_percent}%"
        return "0%"
    discount_applied.short_description = "Discount"


@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ("code", "discount_percent", "active")
    list_filter = ("active",)
    search_fields = ("code",)
    ordering = ("-id",)
