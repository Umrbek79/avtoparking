from django.core.management.base import BaseCommand
from parking.models import Parking
from parking.views import auto_close_old_sessions


class Command(BaseCommand):
    help = 'Closes ACTIVE parking sessions older than ParkingSettings.auto_close_days'

    def handle(self, *args, **options):
        parkings = Parking.objects.all()
        for parking in parkings:
            auto_close_old_sessions(parking)
        self.stdout.write(self.style.SUCCESS(f'auto_close_sessions finished for {parkings.count()} parkings'))
