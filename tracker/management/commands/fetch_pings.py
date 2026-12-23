from django.core.management.base import BaseCommand  

from tracker.datasources.base import DataSource           
from tracker.datasources.simulator import SimulatorSource
from tracker.models import Ping, Shark,Alert
from tracker.services.alerts import create_alerts      
from tracker.ratelimit import allow_fetch    


def get_data_source() -> DataSource:
    """The ONE place that decides which data source we use."""
    return SimulatorSource()


class Command(BaseCommand):
    help = "Fetch new shark pings from the data source and save them."

    def handle(self, *args, **options):
        source = get_data_source()
        if allow_fetch(type(source).__name__):
            pings = source.fetch_new_pings()
        else:
            pings = []
            self.stdout.write("Skipped fetching: asked too recently.")

        created_count = 0
        skipped_count = 0

        for data in pings:
            shark, _ = Shark.objects.get_or_create(
                name=data.shark_name,
                defaults={
                    "species": data.species,
                    "length_m": data.length_m,
                    "weight_kg": data.weight_kg,
                    "is_simulated": data.is_simulated,
                },
            )
            _, was_created = Ping.objects.get_or_create(
                shark=shark,
                timestamp=data.timestamp,
                defaults={
                    "latitude": data.latitude,
                    "longitude": data.longitude,
                },
            )
            if was_created:
                created_count += 1
            else:
                skipped_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Fetched {len(pings)} pings: "
                f"{created_count} new, {skipped_count} duplicates skipped."
            )
        )
        unchecked = Ping.objects.filter(checked=False).select_related("shark")
        alerts = create_alerts(unchecked)
        self.stdout.write(f"Created {len(alerts)} new alerts.")

        waiting = Alert.objects.filter(emailed_at__isnull=True).count()
        self.stdout.write(f"{waiting} emails waiting to be retried.")