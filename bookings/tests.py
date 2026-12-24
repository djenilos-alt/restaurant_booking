from datetime import time, timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from bookings.models import Booking
from bookings.services.booking_service import create_booking
from restaurants.models import DiningRoom, DiningTable, Restaurant


class BookingServiceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.restaurant = Restaurant.objects.create(
            name="La Tavola",
            description="Современный ресторан европейской кухни.",
            is_active=True,
        )
        cls.room = DiningRoom.objects.create(
            restaurant=cls.restaurant,
            name="Основной зал",
            is_active=True,
        )
        cls.table = DiningTable.objects.create(
            room=cls.room,
            number="TEST-1",
            seats=4,
            is_active=True,
        )

    def setUp(self):
        self.booking_date = (
            timezone.localdate() + timedelta(days=1)
        )

    def create_test_booking(self, **kwargs):
        data = {
            "table_id": self.table.pk,
            "guest_name": "Иван Иванов",
            "guest_email": "ivan@example.com",
            "guest_phone": "+79990000000",
            "booking_date": self.booking_date,
            "start_time": time(18, 0),
            "end_time": time(19, 0),
            "guests_count": 2,
        }
        data.update(kwargs)
        return create_booking(**data)

    def test_create_booking_successfully(self):
        booking = self.create_test_booking()

        self.assertEqual(booking.table, self.table)
        self.assertEqual(booking.status, Booking.Status.NEW)
        self.assertEqual(booking.guests_count, 2)

    def test_reject_booking_with_too_many_guests(self):
        with self.assertRaises(ValidationError):
            self.create_test_booking(guests_count=5)

    def test_reject_overlapping_booking(self):
        self.create_test_booking()

        with self.assertRaises(ValidationError):
            self.create_test_booking(
                start_time=time(18, 30),
                end_time=time(19, 30),
            )

    def test_allow_booking_after_previous_booking(self):
        self.create_test_booking()

        booking = self.create_test_booking(
            start_time=time(19, 0),
            end_time=time(20, 0),
        )

        self.assertIsNotNone(booking.pk)

    def test_allow_booking_after_cancellation(self):
        previous_booking = self.create_test_booking()
        previous_booking.status = Booking.Status.CANCELLED
        previous_booking.save(update_fields=["status"])

        new_booking = self.create_test_booking()

        self.assertIsNotNone(new_booking.pk)

    def test_reject_booking_for_past_date(self):
        with self.assertRaises(ValidationError):
            self.create_test_booking(
                booking_date=(
                    timezone.localdate() - timedelta(days=1)
                ),
            )

    def test_reject_booking_with_invalid_time_interval(self):
        with self.assertRaises(ValidationError):
            self.create_test_booking(
                start_time=time(19, 0),
                end_time=time(18, 0),
            )

    def test_reject_booking_for_inactive_table(self):
        self.table.is_active = False
        self.table.save(update_fields=["is_active"])

        with self.assertRaises(ValidationError):
            self.create_test_booking()
