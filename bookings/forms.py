from django import forms

from restaurants.models import DiningTable


class BookingForm(forms.Form):
    guest_name = forms.CharField(
        label="Ваше имя",
        max_length=150,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Иван Иванов"}
        ),
    )

    guest_email = forms.EmailField(
        label="Электронная почта",
        widget=forms.EmailInput(
            attrs={"class": "form-control", "placeholder": "mail@example.com"}
        ),
    )

    guest_phone = forms.CharField(
        label="Телефон",
        max_length=30,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "+7 999 123-45-67"}
        ),
    )

    booking_date = forms.DateField(
        label="Дата посещения",
        widget=forms.DateInput(
            attrs={"class": "form-control", "type": "date"},
            format="%Y-%m-%d",
        ),
        input_formats=["%Y-%m-%d"],
    )

    start_time = forms.TimeField(
        label="Время начала",
        widget=forms.TimeInput(
            attrs={"class": "form-control", "type": "time"},
            format="%H:%M",
        ),
        input_formats=["%H:%M"],
    )

    guests_count = forms.IntegerField(
        label="Количество гостей",
        min_value=1,
        widget=forms.NumberInput(
            attrs={"class": "form-control", "min": 1}
        ),
    )

    table = forms.ModelChoiceField(
        label="Столик",
        queryset=DiningTable.objects.none(),
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    comment = forms.CharField(
        label="Комментарий",
        required=False,
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Дополнительные пожелания",
            }
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["table"].queryset = (
            DiningTable.objects.filter(
                is_active=True,
                room__is_active=True,
                room__restaurant__is_active=True,
            )
            .select_related("room", "room__restaurant")
            .order_by("room__name", "number")
        )

    def clean(self):
        cleaned_data = super().clean()

        booking_date = cleaned_data.get("booking_date")
        start_time = cleaned_data.get("start_time")
        guests_count = cleaned_data.get("guests_count")
        table = cleaned_data.get("table")

        if table and guests_count and guests_count > table.seats:
            self.add_error(
                "guests_count",
                "Количество гостей превышает вместимость столика.",
            )

        if booking_date and start_time:
            from datetime import datetime

            from django.utils import timezone

            booking_start = timezone.make_aware(
                datetime.combine(booking_date, start_time)
            )

            if booking_start <= timezone.now():
                self.add_error(
                    "booking_date",
                    "Выберите будущую дату и время.",
                )

        return cleaned_data
