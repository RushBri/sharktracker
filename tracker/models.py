from django.db import models
from django.conf import settings


class Shark(models.Model):
    name = models.CharField(max_length=100)
    species = models.CharField(max_length=100)
    length_m = models.FloatField(null=True,blank=True)     # length in meters, may be unknown
    weight_kg = models.FloatField(null=True,blank=True)   # weight in kilograms, may be unknown
    is_simulated = models.BooleanField(default=True)  # True for fake sharks, default to True

    def __str__(self):
        return self.name


class Ping(models.Model):
    shark = models.ForeignKey(Shark, on_delete=models.CASCADE)
    latitude = models.FloatField()
    longitude = models.FloatField()
    timestamp = models.DateTimeField()  # when the ping was recorded
    checked = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["shark", "timestamp"],
                name="unique_ping_per_shark_and_time",
            )
        ]

    def __str__(self):
        return f"{self.shark.name} at {self.timestamp}"


class WatchedArea(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    latitude = models.FloatField()
    longitude = models.FloatField()
    radius_km = models.FloatField()

    def __str__(self):
        return f"{self.name} ({self.radius_km} km)"


class Alert(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    shark = models.ForeignKey(Shark, on_delete=models.CASCADE)
    ping = models.ForeignKey(Ping, on_delete=models.CASCADE)
    watched_area = models.ForeignKey(WatchedArea, on_delete=models.CASCADE)
    sent_at = models.DateTimeField(auto_now_add=True)
    emailed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["watched_area", "ping"],
                name="unique_alert_per_area_and_ping",
            )
        ]

    def __str__(self):
        return f"Alert for {self.user} - {self.shark.name} near {self.watched_area.name}"


class FetchState(models.Model):
    source = models.CharField(max_length=100, unique=True)
    last_fetched_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.source}: {self.last_fetched_at}"