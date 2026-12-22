import pytest
from django.core.management import call_command
from django_q.models import Schedule


@pytest.mark.django_db
def test_setup_schedule_twice_makes_one_schedule():
    call_command("setup_schedule")
    call_command("setup_schedule")
    assert Schedule.objects.filter(name="fetch-pings").count() == 1