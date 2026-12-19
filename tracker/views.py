from django.http import JsonResponse
from django.shortcuts import render

from .models import Ping, Shark


def map_page(request):
    return render(request, "tracker/map.html")


def latest_sharks_json(request):
    sharks_data = []

    for shark in Shark.objects.all():
        latest_ping = (
            Ping.objects.filter(shark=shark).order_by("-timestamp").first()
        )

        if latest_ping is None:
            continue

        sharks_data.append(
            {
                "id": shark.id,
                "name": shark.name,
                "species": shark.species,
                "is_simulated": shark.is_simulated,
                "latitude": latest_ping.latitude,
                "longitude": latest_ping.longitude,
                "timestamp": latest_ping.timestamp.isoformat(),
            }
        )

    return JsonResponse({"sharks": sharks_data})