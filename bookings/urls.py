from django.urls import path

from bookings import views

app_name = "bookings"

urlpatterns = [
    path("", views.booking_create, name="create"),
    path(
        "success/<int:booking_id>/",
        views.booking_success,
        name="success",
    ),
]
