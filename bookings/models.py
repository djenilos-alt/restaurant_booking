from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q

from restaurants.models import DiningTable


class Booking(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Новая"
        CONFIRMED = "confirmed", "Подтверждена"
        CANCELLED = "cancelled", "Отменена"
        COMPLETED = "completed", "Завершена"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="bookings",
        verbose_name="пользователь",
        null=True,
        blank=True,
    )
    table = models.ForeignKey(
        DiningTable,
        on_delete=models.PROTECT,
        related_name="bookings",
        verbose_name="столик",
    )
    guest_name = models.CharField(
        "имя гостя",
        max_length=150,
    )
    guest_email = models.EmailField(
        "электронная почта",
    )
    guest_phone = models.CharField(
        "телефон",
        max_length=30,
    )
    booking_date = models.DateField(
        "дата бронирования",
    )
    start_time = models.TimeField(
        "время начала",
    )
    end_time = models.TimeField(
        "время окончания",
    )
    guests_count = models.PositiveSmallIntegerField(
        "количество гостей",
        validators=[MinValueValidator(1)],
    )
    status = models.CharField(
        "статус",
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
    )
    comment = models.TextField(
        "комментарий",
        blank=True,
    )
    created_at = models.DateTimeField(
        "дата создания",
        auto_now_add=True,
    )
    updated_at = models.DateTimeField(
        "дата обновления",
        auto_now=True,
    )

    class Meta:
        verbose_name = "бронирование"
        verbose_name_plural = "бронирования"
        ordering = ["-booking_date", "start_time"]
        constraints = [
            models.CheckConstraint(
                condition=Q(end_time__gt=F("start_time")),
                name="booking_end_after_start",
            ),
            models.CheckConstraint(
                condition=Q(guests_count__gte=1),
                name="booking_guests_gte_1",
            ),
        ]

    def __str__(self):
        return (
            f"{self.guest_name} — столик {self.table.number}, "
            f"{self.booking_date} {self.start_time}"
        )
