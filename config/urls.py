from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("bookings/", include("bookings.urls")),
    path("", include("pages.urls")),
]
