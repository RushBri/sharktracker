import pytest
from django.urls import reverse
from django.utils import timezone

from tracker.models import Alert, Ping, Shark, WatchedArea


@pytest.fixture
def owner(django_user_model):
    return django_user_model.objects.create_user(username="owner", password="pw")


@pytest.fixture
def intruder(django_user_model):
    return django_user_model.objects.create_user(username="intruder", password="pw")


@pytest.fixture
def area(owner):
    return WatchedArea.objects.create(
        user=owner, name="Secret Cove", latitude=40.5, longitude=-73.5, radius_km=10
    )


def test_logged_out_visitor_is_sent_to_login(client, db):
    response = client.get(reverse("tracker:area_list"))
    assert response.status_code == 302
    assert "/accounts/login/" in response.url


def test_area_list_shows_only_your_own(client, owner, intruder, area):
    client.force_login(owner)
    assert "Secret Cove" in client.get(reverse("tracker:area_list")).content.decode()

    client.force_login(intruder)
    assert "Secret Cove" not in client.get(reverse("tracker:area_list")).content.decode()


def test_areas_json_hides_other_users_areas(client, intruder, area):
    client.force_login(intruder)
    response = client.get(reverse("tracker:my_areas_json"))
    assert response.json() == {"areas": []}


def test_cannot_edit_someone_elses_area(client, intruder, area):
    client.force_login(intruder)
    url = reverse("tracker:area_edit", args=[area.id])
    response = client.post(
        url, {"name": "Hacked", "latitude": 0, "longitude": 0, "radius_km": 1}
    )
    area.refresh_from_db()
    assert response.status_code == 404
    assert area.name == "Secret Cove"


def test_cannot_delete_someone_elses_area(client, intruder, area):
    client.force_login(intruder)
    response = client.post(reverse("tracker:area_delete", args=[area.id]))
    assert response.status_code == 404
    assert WatchedArea.objects.filter(id=area.id).exists()


def test_new_area_belongs_to_logged_in_user(client, owner):
    client.force_login(owner)
    client.post(
        reverse("tracker:area_create"),
        {"name": "My Beach", "latitude": 40, "longitude": -73, "radius_km": 5},
    )
    assert WatchedArea.objects.get(name="My Beach").user == owner


def test_alert_history_shows_only_your_own(client, owner, intruder, area):
    shark = Shark.objects.create(name="Test Shark", species="Mako")
    ping = Ping.objects.create(
        shark=shark, latitude=40.5, longitude=-73.5, timestamp=timezone.now()
    )
    Alert.objects.create(user=owner, shark=shark, ping=ping, watched_area=area)

    client.force_login(owner)
    assert "Secret Cove" in client.get(reverse("tracker:alert_list")).content.decode()

    client.force_login(intruder)
    assert "Secret Cove" not in client.get(reverse("tracker:alert_list")).content.decode()