from django.contrib import admin
from .models import Alert, Ping, Shark, WatchedArea,FetchState


@admin.register(Shark)
class SharkAdmin(admin.ModelAdmin):
    list_display = ("name", "species", "length_m", "is_simulated")


@admin.register(Ping)
class PingAdmin(admin.ModelAdmin):
    list_display = ("shark", "latitude", "longitude", "timestamp")
    list_filter = ("shark",)


@admin.register(WatchedArea)
class WatchedAreaAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "radius_km")


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ("user", "shark", "watched_area", "sent_at")



admin.site.register(FetchState)
