from django.core.management.base import BaseCommand
from django_q.models import Schedule


class Command(BaseCommand):
    help = "Create or update the automatic fetch schedule."

    def handle(self, *args, **options):
        Schedule.objects.update_or_create(
            name="fetch-pings",
            defaults={
                "func": "django.core.management.call_command",
                "args": "'fetch_pings'",
                "schedule_type": Schedule.MINUTES,
                "minutes": 5,
                "repeats": -1,
            },
        )
        self.stdout.write("fetch_pings is scheduled every 5 minutes.")