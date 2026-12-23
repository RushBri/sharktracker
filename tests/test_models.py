import pytest
from django.db import IntegrityError
from django.utils import timezone

from tracker.models import Alert, Ping, Shark, WatchedArea


@pytest.fixture
def shark(db):
    return Shark.objects.create(name="Test Shark", species="White shark")


@pytest.fixture
def ping(shark):
    return Ping.objects.create(
        shark=shark, latitude=40.5, longitude=-73.5, timestamp=timezone.now()
    )


@pytest.fixture
def area(django_user_model):
    user = django_user_model.objects.create_user(username="sam", password="pw")
    return WatchedArea.objects.create(
        user=user, name="Jones Beach", latitude=40.59, longitude=-73.51, radius_km=10
    )


def test_new_shark_is_marked_simulated(shark):
    assert shark.is_simulated is True


def test_area_text_shows_name_and_radius(area):
    assert str(area) == "Jones Beach (10 km)"


def test_duplicate_ping_is_rejected(ping):
    with pytest.raises(IntegrityError):
        Ping.objects.create(
            shark=ping.shark, latitude=0, longitude=0, timestamp=ping.timestamp
        )


def test_two_sharks_can_ping_at_the_same_time(ping):
    other = Shark.objects.create(name="Other", species="Mako")
    Ping.objects.create(shark=other, latitude=0, longitude=0, timestamp=ping.timestamp)
    assert Ping.objects.count() == 2


def test_duplicate_alert_is_rejected(ping, area):
    details = {"user": area.user, "shark": ping.shark, "ping": ping, "watched_area": area}
    Alert.objects.create(**details)
    with pytest.raises(IntegrityError):
        Alert.objects.create(**details)