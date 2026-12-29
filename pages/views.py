from django.shortcuts import render
from restaurants.models import Restaurant


def home(request):
    return render(request, "pages/home.html")


def about(request):
    return render(request, "pages/about.html")


def contacts(request):
    restaurant = Restaurant.objects.filter(is_active=True).first()

    return render(
        request,
        "pages/contacts.html",
        {"restaurant": restaurant},
    )
