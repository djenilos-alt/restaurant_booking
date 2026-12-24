from django.db import models


class Restaurant(models.Model):
    name = models.CharField(
        "название",
        max_length=150,
    )
    description = models.TextField(
        "описание",
        blank=True,
    )
    address = models.CharField(
        "адрес",
        max_length=255,
        blank=True,
    )
    phone = models.CharField(
        "телефон",
        max_length=30,
        blank=True,
    )
    email = models.EmailField(
        "электронная почта",
        blank=True,
    )
    opening_hours = models.TextField(
        "часы работы",
        blank=True,
    )
    is_active = models.BooleanField(
        "активен",
        default=True,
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
        verbose_name = "ресторан"
        verbose_name_plural = "рестораны"
        ordering = ["name"]

    def __str__(self):
        return self.name


class DiningRoom(models.Model):
    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.PROTECT,
        related_name="rooms",
        verbose_name="ресторан",
    )
    name = models.CharField(
        "название зала",
        max_length=100,
    )
    description = models.TextField(
        "описание",
        blank=True,
    )
    is_active = models.BooleanField(
        "активен",
        default=True,
    )

    class Meta:
        verbose_name = "зал"
        verbose_name_plural = "залы"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["restaurant", "name"],
                name="unique_room_name_per_restaurant",
            ),
        ]

    def __str__(self):
        return f"{self.restaurant.name} — {self.name}"


class DiningTable(models.Model):
    room = models.ForeignKey(
        DiningRoom,
        on_delete=models.PROTECT,
        related_name="tables",
        verbose_name="зал",
    )
    number = models.CharField(
        "номер столика",
        max_length=10,
    )
    seats = models.PositiveSmallIntegerField(
        "количество мест",
    )
    description = models.CharField(
        "описание",
        max_length=255,
        blank=True,
    )
    is_active = models.BooleanField(
        "доступен для бронирования",
        default=True,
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
        verbose_name = "столик"
        verbose_name_plural = "столики"
        ordering = ["number"]
        constraints = [
            models.UniqueConstraint(
                fields=["room", "number"],
                name="unique_table_number_per_room",
            ),
            models.CheckConstraint(
                condition=models.Q(seats__gte=1),
                name="table_seats_gte_1",
            ),
        ]

    def __str__(self):
        return (
            f"{self.room.name} — столик {self.number} "
            f"({self.seats} мест)"
        )
