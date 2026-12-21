import math

EARTH_RADIUS_KM = 6371.0


def haversine_km(lat1, lon1, lat2, lon2):
    """Return the distance in km between two points on Earth."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    )
    a = min(1.0, a)
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(a))


def find_matches(pings, areas):
    """Return (area, ping) pairs where the ping is inside the area."""
    matches = []
    for area in areas:
        for ping in pings:
            distance = haversine_km(
                area.latitude, area.longitude, ping.latitude, ping.longitude
            )
            if distance <= area.radius_km:
                matches.append((area, ping))
    return matches