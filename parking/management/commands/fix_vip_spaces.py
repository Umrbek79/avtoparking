from django.core.management.base import BaseCommand
from django.core.cache import cache
from parking.models import VIPNomer


class Command(BaseCommand):
    help = 'Удаляет пробелы из VIP-номеров. При совпадении после очистки — объединяет дубликаты.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Показать что будет сделано, не сохраняя изменения',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN — изменения не сохраняются\n'))

        dirty = VIPNomer.objects.filter(nomer__contains=' ').select_related('parking')
        if not dirty.exists():
            self.stdout.write(self.style.SUCCESS('Пробелов в VIP-номерах не найдено.'))
            return

        updated = 0
        merged = 0
        parking_ids = set()

        for item in dirty:
            clean = item.nomer.replace(' ', '').upper()
            existing = (
                VIPNomer.objects
                .filter(parking=item.parking, nomer=clean)
                .exclude(pk=item.pk)
                .first()
            )

            if existing:
                # Дубликат уже есть — сохраняем примечание если у чистого пусто
                if not existing.primech and item.primech:
                    self.stdout.write(
                        f'  MERGE  [{item.parking.nomi}] «{item.nomer}» → «{clean}»'
                        f'  (перенос примечания: «{item.primech}»)'
                    )
                    if not dry_run:
                        existing.primech = item.primech
                        existing.save(update_fields=['primech'])
                else:
                    self.stdout.write(
                        f'  SKIP   [{item.parking.nomi}] «{item.nomer}» — «{clean}» уже существует, удаляем дубль'
                    )
                if not dry_run:
                    item.delete()
                merged += 1
            else:
                self.stdout.write(
                    f'  FIX    [{item.parking.nomi}] «{item.nomer}» → «{clean}»'
                )
                if not dry_run:
                    item.nomer = clean
                    item.save(update_fields=['nomer'])
                updated += 1

            parking_ids.add(item.parking_id)

        if not dry_run:
            for pid in parking_ids:
                cache.delete(f'vip_map_{pid}')

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS(
            f'Готово: исправлено {updated}, объединено дублей {merged}.'
            + (' (dry run)' if dry_run else '')
        ))
