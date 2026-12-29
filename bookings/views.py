from datetime import datetime, timedelta

from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render

from bookings.forms import BookingForm
from bookings.models import Booking
from bookings.services.booking_service import create_booking


def booking_create(request):
    if request.method == "POST":
        form = BookingForm(request.POST)

        if form.is_valid():
            data = form.cleaned_data

            start_datetime = datetime.combine(
                data["booking_date"],
                data["start_time"],
            )
            end_datetime = start_datetime + timedelta(hours=2)

            if end_datetime.date() != data["booking_date"]:
                form.add_error(
                    "start_time",
                    "Бронирование не может выходить за пределы дня.",
                )
            else:
                try:
                    booking = create_booking(
                        table_id=data["table"].pk,
                        guest_name=data["guest_name"],
                        guest_email=data["guest_email"],
                        guest_phone=data["guest_phone"],
                        booking_date=data["booking_date"],
                        start_time=data["start_time"],
                        end_time=end_datetime.time(),
                        guests_count=data["guests_count"],
                        comment=data["comment"],
                        user=(
                            request.user
                            if request.user.is_authenticated
                            else None
                        ),
                    )
                    return redirect(
                        "bookings:success",
                        booking_id=booking.pk,
                    )
                except ValidationError as error:
                    form.add_error(None, error)

    else:
        form = BookingForm()

    return render(request, "bookings/booking_form.html", {"form": form})


def booking_success(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id)

    return render(
        request,
        "bookings/booking_success.html",
        {"booking": booking},
    )
