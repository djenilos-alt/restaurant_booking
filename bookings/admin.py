from django.contrib import admin

from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        "guest_name",
        "table",
        "booking_date",
        "start_time",
        "end_time",
        "guests_count",
        "status",
    )
    list_filter = (
        "status",
        "booking_date",
        "table__room",
    )
    search_fields = (
        "guest_name",
        "guest_email",
        "guest_phone",
        "table__number",
    )
    list_editable = ("status",)
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    date_hierarchy = "booking_date"
    ordering = ("-booking_date", "start_time")
