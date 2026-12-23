import pytest
from django.core.management import call_command

from tracker.management.commands import fetch_pings

pytestmark = pytest.mark.django_db


class CountingSource:
    def __init__(self):
        self.calls = 0

    def fetch_new_pings(self):
        self.calls += 1
        return []


def test_second_run_does_not_ask_again(monkeypatch, settings):
    settings.FETCH_MIN_INTERVAL_SECONDS = 240
    source = CountingSource()
    monkeypatch.setattr(fetch_pings, "get_data_source", lambda: source)

    call_command("fetch_pings")
    call_command("fetch_pings")

    assert source.calls == 1