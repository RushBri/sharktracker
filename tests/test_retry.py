import pytest
from django.contrib.auth.models import User
from django.core.management import call_command
from django.utils import timezone

from tracker.models import Alert, Ping, Shark, WatchedArea
from tracker.services.alerts import create_alerts, send_pending_emails


def fake_failure(*args, **kwargs):
    raise RuntimeError("pretend something broke")


def make_matching_ping():
    """A user, a watched area, and a ping in the middle of it."""
    user = User.objects.create_user("sam", email="sam@example.com")
    WatchedArea.objects.create(
        user=user, name="Test Beach",
        latitude=39.75, longitude=-72.15, radius_km=1,
    )
    shark = Shark.objects.create(name="Test Shark", species="White shark")
    return Ping.objects.create(
        shark=shark, latitude=39.75, longitude=-72.15,
        timestamp=timezone.now(),
    )


@pytest.mark.django_db
def test_next_run_recovers_after_crash(monkeypatch):
    ping = make_matching_ping()
    monkeypatch.setattr(
        "tracker.management.commands.fetch_pings.create_alerts", fake_failure
    )
    with pytest.raises(RuntimeError):
        call_command("fetch_pings")

    monkeypatch.undo()
    call_command("fetch_pings")

    assert Alert.objects.filter(ping=ping).count() == 1


@pytest.mark.django_db
def test_failed_email_is_retried(monkeypatch, mailoutbox):
    ping = make_matching_ping()
    monkeypatch.setattr("tracker.services.alerts.send_mail", fake_failure)
    create_alerts([ping])

    assert Alert.objects.get(ping=ping).emailed_at is None
    assert len(mailoutbox) == 0

    monkeypatch.undo()
    send_pending_emails()

    assert Alert.objects.get(ping=ping).emailed_at is not None
    assert len(mailoutbox) == 1