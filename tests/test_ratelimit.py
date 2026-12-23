from datetime import timedelta

import pytest
from django.utils import timezone

from tracker.ratelimit import allow_fetch

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def four_minute_wait(settings):
    settings.FETCH_MIN_INTERVAL_SECONDS = 240


def test_first_fetch_is_allowed():
    assert allow_fetch("fake") is True


def test_too_soon_is_blocked():
    start = timezone.now()
    allow_fetch("fake", now=start)
    assert allow_fetch("fake", now=start + timedelta(seconds=239)) is False


def test_allowed_after_wait():
    start = timezone.now()
    allow_fetch("fake", now=start)
    assert allow_fetch("fake", now=start + timedelta(seconds=240)) is True


def test_sources_are_limited_separately():
    start = timezone.now()
    allow_fetch("one", now=start)
    assert allow_fetch("two", now=start) is True