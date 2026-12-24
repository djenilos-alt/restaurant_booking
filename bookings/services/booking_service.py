from datetime import datetime

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from restaurants.models import DiningTable

from bookings.models import Booking


@transaction.atomic
def create_booking(
    *,
    table_id,
    guest_name,
    guest_email,
    guest_phone,
    booking_date,
    start_time,
    end_time,
    guests_count,
    user=None,
    comment="",
):
    try:
        table = (
            DiningTable.objects
            .select_for_update()
            .select_related("room__restaurant")
            .get(pk=table_id)
        )
    except DiningTable.DoesNotExist as exc:
        raise ValidationError(
            "Выбранный столик не существует."
        ) from exc

    if not table.is_active:
        raise ValidationError(
            "Этот столик недоступен для бронирования."
        )

    if not table.room.is_active:
        raise ValidationError(
            "Выбранный зал временно недоступен."
        )

    if not table.room.restaurant.is_active:
        raise ValidationError(
            "Ресторан временно не принимает бронирования."
        )

    if guests_count < 1:
        raise ValidationError(
            "Количество гостей должно быть не менее одного."
        )

    if guests_count > table.seats:
        raise ValidationError(
            "Количество гостей превышает вместимость столика."
        )

    if end_time <= start_time:
        raise ValidationError(
            "Время окончания должно быть позже времени начала."
        )

    booking_start = timezone.make_aware(
        datetime.combine(booking_date, start_time)
    )

    if booking_start <= timezone.now():
        raise ValidationError(
            "Нельзя забронировать столик на прошедшую дату или время."
        )

    overlapping_bookings = Booking.objects.filter(
        table=table,
        booking_date=booking_date,
        start_time__lt=end_time,
        end_time__gt=start_time,
        status__in=[
            Booking.Status.NEW,
            Booking.Status.CONFIRMED,
        ],
    )

    if overlapping_bookings.exists():
        raise ValidationError(
            "Этот столик уже забронирован на выбранное время."
        )

    return Booking.objects.create(
        user=user,
        table=table,
        guest_name=guest_name,
        guest_email=guest_email,
        guest_phone=guest_phone,
        booking_date=booking_date,
        start_time=start_time,
        end_time=end_time,
        guests_count=guests_count,
        comment=comment,
    )
