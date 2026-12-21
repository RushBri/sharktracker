from tracker.geo import find_matches, haversine_km
from tracker.models import Ping, WatchedArea


def make_area(radius_km=10, longitude=-73.51):
    return WatchedArea(
        name="Test", latitude=40.59, longitude=longitude, radius_km=radius_km
    )


def make_ping(longitude):
    return Ping(latitude=40.59, longitude=longitude)


def test_ping_inside_matches():
    area, ping = make_area(), make_ping(-73.44)
    assert find_matches([ping], [area]) == [(area, ping)]


def test_ping_outside_does_not_match():
    assert find_matches([make_ping(-73.35)], [make_area()]) == []


def test_ping_exactly_on_the_edge_matches():
    ping = make_ping(-73.40)
    edge = haversine_km(40.59, -73.51, 40.59, -73.40)
    area = make_area(radius_km=edge)
    assert find_matches([ping], [area]) == [(area, ping)]


def test_ping_just_past_the_edge_does_not_match():
    edge = haversine_km(40.59, -73.51, 40.59, -73.40)
    area = make_area(radius_km=edge - 0.001)
    assert find_matches([make_ping(-73.40)], [area]) == []


def test_one_ping_can_match_two_areas():
    first = make_area()
    second = make_area(radius_km=25, longitude=-73.25)
    ping = make_ping(-73.44)
    assert find_matches([ping], [first, second]) == [(first, ping), (second, ping)]


def test_no_pings_means_no_matches():
    assert find_matches([], [make_area()]) == []