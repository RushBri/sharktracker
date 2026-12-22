from tracker.geo import find_matches
from tracker.models import Alert, WatchedArea
from django.conf import settings
from django.core.mail import send_mail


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


def create_alerts(pings):
    """Save an Alert for each new match and return the new ones."""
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
            send_alert_email(alert)

    return new_alerts