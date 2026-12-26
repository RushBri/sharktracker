from dataclasses import dataclass
import math
import random

from django.utils import timezone

from tracker.datasources.base import DataSource, PingData
from tracker.models import Ping


# The "ocean box" the simulated sharks stay inside (degrees).
# Latitude = north/south, longitude = east/west (negative = west of Greenwich).
LAT_MIN, LAT_MAX = 39.0, 40.50
LON_MIN, LON_MAX = -73.8, -70.5

# Each run of the simulator moves every shark this many hours of travel.
HOURS_PER_RUN = 3
# Roughly how many kilometers one degree of latitude covers.
KM_PER_DEGREE_LAT = 111.0


@dataclass(frozen=True)
class SimSharkSpec:
    """The fixed facts about one simulated shark."""

    name: str
    species: str
    length_m: float
    weight_kg: float
    speed_kmh: float
    start_lat: float
    start_lon: float


SHARK_SPECS = [
    SimSharkSpec("Sim Bri", "Great white shark", 4.5, 900, 4.0, 40.30, -73.20),
    SimSharkSpec("Sim JawShua", "Shortfin mako", 3.0, 250, 6.0, 40.10, -72.40),
    SimSharkSpec("Sim Bittney", "Tiger shark", 3.8, 600, 3.0, 39.60, -73.40),
    SimSharkSpec("Sim Sharkira", "Blue shark", 2.8, 150, 4.0, 39.90, -71.60),
    SimSharkSpec("Sim Sharknado", "Common thresher", 3.2, 300, 3.5, 40.35, -71.00),
    SimSharkSpec("Sim Finn", "Great hammerhead", 3.5, 350, 4.5, 39.30, -72.50),
    SimSharkSpec("Sim Jawsper", "Sand tiger shark", 2.7, 130, 2.5, 40.40, -73.50),
    SimSharkSpec("Sim Finoncé", "Dusky shark", 3.1, 200, 4.0, 39.70, -72.90),
    SimSharkSpec("Sim Jawsica", "Sandbar shark", 2.0, 70, 3.0, 40.20, -73.60),
    SimSharkSpec("Sim Bitey", "Porbeagle", 2.5, 140, 4.5, 39.50, -71.20),
    SimSharkSpec("Sim Gill", "Basking shark", 7.0, 3000, 3.0, 39.20, -73.00),
]

def move(lat, lon, heading_deg, distance_km):
    """Travel distance_km from (lat, lon) along a compass heading.

    Heading: 0 = north, 90 = east, 180 = south, 270 = west.
    """
    heading = math.radians(heading_deg)
    north_km = distance_km * math.cos(heading)
    east_km = distance_km * math.sin(heading)
    new_lat = lat + north_km / KM_PER_DEGREE_LAT
    new_lon = lon + east_km / (KM_PER_DEGREE_LAT * math.cos(math.radians(lat)))
    return new_lat, new_lon


def _bounce(value, low, high):
    """Reflect a value back inside [low, high], like a ball off a pool cushion."""
    if value > high:
        value = 2 * high - value
    elif value < low:
        value = 2 * low - value
    return min(max(value, low), high)


def keep_in_box(lat, lon):
    """Bounce a position back inside the ocean box."""
    return _bounce(lat, LAT_MIN, LAT_MAX), _bounce(lon, LON_MIN, LON_MAX)


def heading_between(lat1, lon1, lat2, lon2):
    """Compass heading (0-360) of travel from point 1 to point 2."""
    north_km = (lat2 - lat1) * KM_PER_DEGREE_LAT
    east_km = (lon2 - lon1) * KM_PER_DEGREE_LAT * math.cos(math.radians(lat1))
    return math.degrees(math.atan2(east_km, north_km)) % 360


class SimulatorSource(DataSource):
    """Fake shark data. Always labeled simulated."""

    def __init__(self, rng=None):
        self.rng = rng or random.Random()

    def fetch_new_pings(self):
        now = timezone.now().replace(second=0, microsecond=0)
        pings = []
        for spec in SHARK_SPECS:
            lat, lon = self._next_position(spec)
            pings.append(
                PingData(
                    shark_name=spec.name,
                    species=spec.species,
                    latitude=round(lat, 5),
                    longitude=round(lon, 5),
                    timestamp=now,
                    is_simulated=True,
                    length_m=spec.length_m,
                    weight_kg=spec.weight_kg,
                )
            )
        return pings

    def _next_position(self, spec):
        """Work out where this shark goes next, continuing from its last pings."""
        recent = list(
            Ping.objects.filter(shark__name=spec.name).order_by("-timestamp")[:2]
        )

        # Never seen before: first ping is the starting spot.
        if not recent:
            return spec.start_lat, spec.start_lon

        last = recent[0]
        if len(recent) == 2:
            before = recent[1]
            heading = heading_between(
                before.latitude, before.longitude, last.latitude, last.longitude
            )
        else:
            heading = self.rng.uniform(0, 360)

        heading += self.rng.uniform(-30, 30)  # a gentle random turn
        distance_km = spec.speed_kmh * HOURS_PER_RUN
        lat, lon = move(last.latitude, last.longitude, heading, distance_km)
        return keep_in_box(lat, lon)