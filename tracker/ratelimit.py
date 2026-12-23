from datetime import timedelta

from django.conf import settings
from django.db.models import Q
from django.utils import timezone

from tracker.models import FetchState


def allow_fetch(source_name, now=None):
    if now is None:
        now = timezone.now()
    wait = timedelta(seconds=settings.FETCH_MIN_INTERVAL_SECONDS)

    FetchState.objects.get_or_create(source=source_name)

    changed = FetchState.objects.filter(
        Q(last_fetched_at__isnull=True) | Q(last_fetched_at__lte=now - wait),
        source=source_name,
    ).update(last_fetched_at=now)

    return changed == 1