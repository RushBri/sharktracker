import pytest

from tracker.geo import haversine_km


def test_same_point_is_zero():
    assert haversine_km(40.59, -73.51, 40.59, -73.51) == 0


def test_one_degree_of_latitude():
    assert haversine_km(40, -73, 41, -73) == pytest.approx(111.195, abs=0.01)


def test_longitude_degrees_shrink_away_from_equator():
    assert haversine_km(60, 0, 60, 1) == pytest.approx(55.60, abs=0.01)


def test_opposite_sides_of_the_earth():
    assert haversine_km(0, 0, 0, 180) == pytest.approx(20015.1, abs=0.1)


def test_crossing_the_date_line():
    assert haversine_km(0, 179.5, 0, -179.5) == pytest.approx(111.195, abs=0.01)


def test_jones_beach_to_robert_moses():
    distance = haversine_km(40.59, -73.51, 40.62, -73.25)
    assert distance == pytest.approx(22.2, abs=0.1)


def test_direction_does_not_matter():
    there = haversine_km(40.59, -73.51, 39.0, -71.0)
    back = haversine_km(39.0, -71.0, 40.59, -73.51)
    assert there == pytest.approx(back)