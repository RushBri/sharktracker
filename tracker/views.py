from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse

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
                "detail_url": reverse("tracker:shark_detail", args=[shark.id]),
            }
        )

    return JsonResponse({"sharks": sharks_data})


def shark_list(request):
    rows = []

    for shark in Shark.objects.order_by("name"):
        shark_pings = Ping.objects.filter(shark=shark)
        rows.append(
            {
                "shark": shark,
                "ping_count": shark_pings.count(),
                "last_ping": shark_pings.order_by("-timestamp").first(),
            }
        )

    return render(request, "tracker/shark_list.html", {"rows": rows})


def shark_detail(request, shark_id):
    shark = get_object_or_404(Shark, pk=shark_id)
    shark_pings = Ping.objects.filter(shark=shark)

    context = {
        "shark": shark,
        "ping_count": shark_pings.count(),
        "recent_pings": shark_pings.order_by("-timestamp")[:10],
    }
    return render(request, "tracker/shark_detail.html", context)


def shark_track_json(request, shark_id):
    shark = get_object_or_404(Shark, pk=shark_id)
    pings = Ping.objects.filter(shark=shark).order_by("timestamp")

    pings_data = []
    for ping in pings:
        pings_data.append(
            {
                "latitude": ping.latitude,
                "longitude": ping.longitude,
                "timestamp": ping.timestamp.isoformat(),
            }
        )

    return JsonResponse(
        {
            "shark": {
                "id": shark.id,
                "name": shark.name,
                "is_simulated": shark.is_simulated,
            },
            "pings": pings_data,
        }
    )