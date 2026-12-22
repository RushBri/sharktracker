import pytest
from django.contrib.auth import get_user_model
from django.core import mail
from django.utils import timezone

from tracker.models import Alert, Ping, Shark, WatchedArea
from tracker.services.alerts import create_alerts

pytestmark = pytest.mark.django_db


def make_area(email="sam@example.com"):
    user = get_user_model().objects.create_user(
        username="sam", email=email, password="test-pass-123"
    )
    return WatchedArea.objects.create(
        user=user, name="Jones Beach",
        latitude=40.59, longitude=-73.51, radius_km=10,
    )


def make_ping(latitude=40.60, longitude=-73.51):
    shark = Shark.objects.create(name="Testy", species="White shark")
    return Ping.objects.create(
        shark=shark, latitude=latitude, longitude=longitude,
        timestamp=timezone.now(),
    )


def test_match_creates_alert():
    area = make_area()
    ping = make_ping()
    new_alerts = create_alerts([ping])
    assert len(new_alerts) == 1
    assert new_alerts[0].watched_area == area
    assert new_alerts[0].user == area.user


def test_far_ping_creates_no_alert():
    make_area()
    ping = make_ping(latitude=39.0, longitude=-72.0)
    assert create_alerts([ping]) == []
    assert Alert.objects.count() == 0


def test_running_twice_makes_no_duplicate():
    make_area()
    ping = make_ping()
    create_alerts([ping])
    assert create_alerts([ping]) == []
    assert Alert.objects.count() == 1


def test_one_email_per_new_alert():
    make_area()
    ping = make_ping()
    create_alerts([ping])
    create_alerts([ping])
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == ["sam@example.com"]
    assert "detected near" in mail.outbox[0].body


def test_user_without_email_still_gets_alert():
    make_area(email="")
    ping = make_ping()
    create_alerts([ping])
    assert Alert.objects.count() == 1
    assert len(mail.outbox) == 0


def test_history_hides_other_users_alerts(client):
    make_area()
    create_alerts([make_ping()])
    other = get_user_model().objects.create_user(username="alex", password="test-pass-123")
    client.force_login(other)
    response = client.get("/alerts/")
    assert response.status_code == 200
    assert "Testy" not in response.content.decode()