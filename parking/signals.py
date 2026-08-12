from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Parking, ParkingSettings, PaidParkingTarif


@receiver(post_save, sender=Parking)
def create_parking_defaults(sender, instance, created, **kwargs):
    """Новая парковка без явных настроек/тарифов работает круглосуточно,
    с автозакрытием зависших сессий через сутки и базовым тарифом."""
    if not created:
        return

    ParkingSettings.objects.get_or_create(
        parking=instance,
        defaults={'work_start': None, 'work_end': None, 'auto_close_days': 1},
    )

    if not PaidParkingTarif.objects.filter(parking=instance).exists():
        PaidParkingTarif.objects.bulk_create([
            PaidParkingTarif(parking=instance, from_minutes=0, to_minutes=10, price=0, label='До 10 минут — бесплатно'),
            PaidParkingTarif(parking=instance, from_minutes=11, to_minutes=1440, price=5000, label='От 11 минут до суток'),
        ])
