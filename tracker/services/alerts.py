import logging

from django.conf import settings
from django.core.mail import send_mail

from tracker.geo import find_matches
from tracker.models import Alert, Ping, WatchedArea
from django.utils import timezone

logger = logging.getLogger(__name__)


def send_alert_email(alert):
    if not alert.user.email:
        return

    label = "[SIMULATED] " if alert.shark.is_simulated else ""
    subject = f"{label}{alert.shark.name} detected near {alert.watched_area.name}"
    message = (
        f"{alert.shark.name} was detected near {alert.watched_area.name} recently.\n"
        f"Ping time: {alert.ping.timestamp:%b %d, %Y %H:%M} UTC\n\n"
        "Tag reports are delayed. This does not mean a shark is there now.\n"
        "This is not a safety system."
    )
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [alert.user.email])


def send_pending_emails():
    """Try every alert whose email step isn't finished."""
    for alert in Alert.objects.filter(emailed_at__isnull=True):
        try:
            send_alert_email(alert)
        except Exception:
            logger.exception("Email failed for alert %s", alert.id)
        else:
            alert.emailed_at = timezone.now()
            alert.save(update_fields=["emailed_at"])


def create_alerts(pings):
    """Save alerts for new matches, tick off the pings, then send emails."""
    pings = list(pings)
    areas = WatchedArea.objects.select_related("user")
    new_alerts = []

    for area, ping in find_matches(pings, areas):
        alert, created = Alert.objects.get_or_create(
            watched_area=area,
            ping=ping,
            defaults={"user": area.user, "shark": ping.shark},
        )
        if created:
            new_alerts.append(alert)

    Ping.objects.filter(id__in=[ping.id for ping in pings]).update(checked=True)
    send_pending_emails()
    return new_alerts