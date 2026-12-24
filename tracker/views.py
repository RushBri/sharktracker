from .forms import WatchedAreaForm
from .models import Ping, Shark, WatchedArea,Alert

from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render,redirect
from django.urls import reverse


from django.core.cache import cache
from .datasources.obis import fetch_sightings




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


def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("tracker:map")
    else:
        form = UserCreationForm()
    return render(request, "registration/signup.html", {"form": form})

@login_required
def area_list(request):
    areas = WatchedArea.objects.filter(user=request.user).order_by("name")
    return render(request, "tracker/area_list.html", {"areas": areas})


@login_required
def area_create(request):
    if request.method == "POST":
        form = WatchedAreaForm(request.POST)
        if form.is_valid():
            area = form.save(commit=False)
            area.user = request.user
            area.save()
            return redirect("tracker:area_list")
    else:
        form = WatchedAreaForm()
    return render(
        request,
        "tracker/area_form.html",
        {"form": form, "title": "Add a watched area"},
    )

@login_required
def area_edit(request, area_id):
    area = get_object_or_404(WatchedArea, id=area_id, user=request.user)
    if request.method == "POST":
        form = WatchedAreaForm(request.POST, instance=area)
        if form.is_valid():
            form.save()
            return redirect("tracker:area_list")
    else:
        form = WatchedAreaForm(instance=area)
    return render(
        request,
        "tracker/area_form.html",
        {"form": form, "title": f"Edit {area.name}"},
    )


@login_required
def area_delete(request, area_id):
    area = get_object_or_404(WatchedArea, id=area_id, user=request.user)
    if request.method == "POST":
        area.delete()
        return redirect("tracker:area_list")
    return render(request, "tracker/area_confirm_delete.html", {"area": area})


def my_areas_json(request):
    if not request.user.is_authenticated:
        return JsonResponse({"areas": []})

    areas = WatchedArea.objects.filter(user=request.user)
    data = [
        {
            "id": area.id,
            "name": area.name,
            "latitude": area.latitude,
            "longitude": area.longitude,
            "radius_km": area.radius_km,
        }
        for area in areas
    ]
    return JsonResponse({"areas": data})


@login_required
def alert_list(request):
    alerts = (
        Alert.objects.filter(user=request.user)
        .select_related("shark", "ping", "watched_area")
        .order_by("-ping__timestamp")
    )
    return render(request, "tracker/alert_list.html", {"alerts": alerts})



def sightings_json(request):
    sightings = cache.get("obis_sightings")
    if sightings is None:
        sightings = fetch_sightings()
        if sightings:
            cache.set("obis_sightings", sightings, 60 * 60 * 24)
    licensed = [s for s in sightings if "creativecommons.org" in s["license"]]
    return JsonResponse({"sightings": licensed})