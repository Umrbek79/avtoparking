from django.core.cache import cache
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from parking.models import Parking, ParkingSession


class Command(BaseCommand):
    help = (
        'Удаляет все сессии (въезд/выезд) и связанные данные об оплате для указанной '
        'парковки, чтобы начать учёт с нуля. Требует явного подтверждения.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            'parking_id',
            type=int,
            help='ID парковки (Parking.id), для которой нужно очистить сессии',
        )
        parser.add_argument(
            '--yes',
            action='store_true',
            help='Не запрашивать подтверждение перед удалением',
        )

    def handle(self, *args, **options):
        parking_id = options['parking_id']
        try:
            parking = Parking.objects.get(pk=parking_id)
        except Parking.DoesNotExist:
            raise CommandError(f'Парковка с id={parking_id} не найдена')

        sessions = ParkingSession.objects.filter(parking=parking)
        count = sessions.count()

        if count == 0:
            self.stdout.write(self.style.WARNING(
                f'У парковки "{parking.nomi}" (id={parking.id}) нет сессий для удаления'
            ))
            return

        if not options['yes']:
            confirm = input(
                f'Будет удалено {count} сессий (вместе с данными об оплате) '
                f'парковки "{parking.nomi}" (id={parking.id}). Продолжить? [y/N]: '
            )
            if confirm.strip().lower() not in ('y', 'yes', 'да'):
                self.stdout.write(self.style.WARNING('Отменено'))
                return

        with transaction.atomic():
            deleted_count, _ = sessions.delete()

        cache.delete(f'exited_today_{parking.id}')
        cache.delete(f'vip_map_{parking.id}')
        cache.delete(f'parking_settings_{parking.id}')
        cache.delete(f'tarifs_{parking.id}')

        self.stdout.write(self.style.SUCCESS(
            f'Удалено {deleted_count} сессий парковки "{parking.nomi}" (id={parking.id})'
        ))
