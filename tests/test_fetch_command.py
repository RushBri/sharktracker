from types import SimpleNamespace

from django.core.management import call_command
from django.utils import timezone

from tracker.management.commands import fetch_pings
from tracker.models import Ping, Shark


def make_data():
    return SimpleNamespace(
        shark_name="Fake Fin", species="Mako", length_m=2.0, weight_kg=90.0,
        is_simulated=True, latitude=40.0, longitude=-73.0, timestamp=timezone.now(),
    )


def use_fake_source(monkeypatch, data):
    class FakeSource:
        def fetch_new_pings(self):
            return [data]

    monkeypatch.setattr(fetch_pings, "get_data_source", lambda: FakeSource())


def test_fetch_saves_shark_and_ping(db, monkeypatch):
    use_fake_source(monkeypatch, make_data())
    call_command("fetch_pings")
    assert Shark.objects.count() == 1
    assert Ping.objects.count() == 1


def test_same_ping_is_saved_once(db, monkeypatch, settings):
    settings.FETCH_MIN_INTERVAL_SECONDS = 0
    use_fake_source(monkeypatch, make_data())
    call_command("fetch_pings")
    call_command("fetch_pings")
    assert Ping.objects.count() == 1


def test_second_fetch_too_soon_is_skipped(db, monkeypatch, settings):
    settings.FETCH_MIN_INTERVAL_SECONDS = 240
    use_fake_source(monkeypatch, make_data())
    call_command("fetch_pings")
    use_fake_source(monkeypatch, make_data())  # a newer ping is now waiting
    call_command("fetch_pings")
    assert Ping.objects.count() == 1