from django.contrib import admin

from .models import DiningRoom, DiningTable, Restaurant


class DiningRoomInline(admin.TabularInline):
    model = DiningRoom
    extra = 1


class DiningTableInline(admin.TabularInline):
    model = DiningTable
    extra = 1


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "phone",
        "email",
        "is_active",
    )
    list_filter = ("is_active",)
    search_fields = ("name", "address")
    inlines = (DiningRoomInline,)


@admin.register(DiningRoom)
class DiningRoomAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "restaurant",
        "is_active",
    )
    list_filter = ("restaurant", "is_active")
    search_fields = ("name", "restaurant__name")
    inlines = (DiningTableInline,)


@admin.register(DiningTable)
class DiningTableAdmin(admin.ModelAdmin):
    list_display = (
        "number",
        "room",
        "seats",
        "is_active",
    )
    list_filter = ("room__restaurant", "room", "is_active")
    search_fields = ("number", "room__name")
