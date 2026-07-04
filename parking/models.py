import calendar
import logging
from math import ceil
from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone

logger = logging.getLogger(__name__)


def _add_months(dt, months):
    month = dt.month - 1 + months
    year = dt.year + month // 12
    month = month % 12 + 1
    from datetime import date
    day = min(dt.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


class Viloyat(models.Model):
    viloyat = models.CharField(max_length=255, verbose_name='Viloyat')

    def __str__(self):
        return self.viloyat

    class Meta:
        verbose_name = 'Viloyat'
        verbose_name_plural = 'Viloyatlar'


class Tumanshahar(models.Model):
    tumanshahar = models.CharField(max_length=50, verbose_name='tuman/shahar')
    viloyat = models.ForeignKey(Viloyat, on_delete=models.CASCADE)

    def __str__(self):
        return self.tumanshahar

    class Meta:
        verbose_name = 'Tuman/Shahar'
        verbose_name_plural = 'Tumanlar/Shaharlar'


class TipAvto(models.Model):
    tip = models.CharField(max_length=50)
    primech = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.tip


class ModelAvto(models.Model):
    modelavto = models.CharField(max_length=50, blank=True, null=True)
    primech = models.CharField(max_length=255, blank=True, null=True)
    def __str__(self):
        return self.modelavto


class Parking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    nomi = models.CharField(max_length=100, null=True)
    viloyat = models.ForeignKey(Viloyat, on_delete=models.CASCADE)
    tumanshahar = models.ForeignKey(Tumanshahar, on_delete=models.CASCADE)
    adres = models.CharField(max_length=100, null=True)
    telefon = models.CharField(max_length=100, null=True)
    direktor = models.CharField(max_length=100, null=True)
    isactive = models.BooleanField(default=True)
    primech = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.nomi + " " + self.tumanshahar.tumanshahar

    class Meta:
        verbose_name = 'Parking'
        verbose_name_plural = 'Parkings'


class Tarif(models.Model):
    parking = models.ForeignKey(Parking, on_delete=models.CASCADE)
    tarif_type = models.CharField(max_length=50)
    tarif = models.DecimalField(max_digits=10, decimal_places=2, default=0.0, blank=True, null=True)
    primech = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.parking.nomi + " " + self.tarif_type


class Devices(models.Model):
    KAMERA = 'KAMERA'
    QR = 'QR'
    DEVICE_TYPE_CHOICES = [
        (KAMERA, 'KAMERA'),
        (QR, 'QR')
    ]
    
    ENTRY = 'ENTRY'
    EXIT = 'EXIT'
    UNIVERSAL = 'UNIVERSAL'
    DIRECTION_CHOICES = [
        (ENTRY, 'Въезд'),
        (EXIT, 'Выезд'),
        (UNIVERSAL, 'Universal')
    ]
    
    parking = models.ForeignKey(Parking, on_delete=models.CASCADE)
    macadress = models.CharField(max_length=50, blank=True, null=True)
    serial = models.CharField(max_length=50, blank=True, null=True)
    kod = models.CharField(max_length=50, blank=True, null=True)
    device_type = models.CharField(
        choices=DEVICE_TYPE_CHOICES, 
        default=KAMERA, 
        max_length=50, 
        blank=True, 
        null=True,
        verbose_name='Тип устройства'
    )
    device_direction = models.CharField(
        choices=DIRECTION_CHOICES,
        max_length=10,
        default=ENTRY,
        verbose_name='Направление',
        help_text='Устройство въезда или выезда'
    )
    primech = models.CharField(max_length=200, blank=True, null=True)
    created = models.DateTimeField(auto_now_add=True)
    objects: models.Manager['Devices']

    def __str__(self):
        labels = {self.ENTRY: 'Въезд', self.EXIT: 'Выезд', self.UNIVERSAL: 'Universal'}
        return f"{self.serial} ({labels.get(self.device_direction, self.device_direction)})"
    
    class Meta:
        verbose_name = 'Устройство'
        verbose_name_plural = 'Устройства'


class Avto(models.Model):
    SOZ = 'SOZ'
    NOSOZ = 'NOSOZ'
    AVARIYA = 'AVARIYADAN KEYIN'
    CHOICES = [
        (SOZ, 'SOZ'),
        (NOSOZ, 'NOSOZ'),
        (AVARIYA, 'AVARIYADAN KEYIN')
    ]
    BENZIN = 'BENZIN'
    METAN = 'METAN'
    PROPAN = 'PROPAN'
    CHOICES_BENZIN = [
        (BENZIN, 'BENZIN'),
        (METAN, 'METAN'),
        (PROPAN, 'PROPAN')
    ]
    YTH = 'YTH'
    QARZ = 'QARZDORLIK'
    QOIDABUZARLIK = 'QOIDABUZARLIK'
    BOSHQA = 'BOSHQA'
    CHOICES_QOIDABUZARLIK = [
        (YTH, 'YTH'),
        (QARZ, 'QARZDORLIK'),
        (QOIDABUZARLIK, 'QOIDABUZARLIK'),
        (BOSHQA, 'BOSHQA')
    ]
    parking = models.ForeignKey(Parking, on_delete=models.CASCADE)
    sana = models.DateTimeField(default=timezone.now)
    nomer = models.CharField(max_length=100, null=True)
    tip = models.ForeignKey(TipAvto, on_delete=models.CASCADE)
    modelavto = models.ForeignKey(ModelAvto, on_delete=models.CASCADE)
    markaavto = models.CharField(max_length=100, null=True)
    xolati = models.CharField(choices=CHOICES, default=SOZ, max_length=20, blank=True, null=True)
    yoqilgi = models.CharField(choices=CHOICES_BENZIN, default=BENZIN, max_length=10, blank=True, null=True)
    xaydovchi_fio = models.CharField(max_length=100, blank=True, null=True)
    olib_keldi = models.CharField(max_length=100, blank=True, null=True)
    sabab = models.CharField(choices=CHOICES_QOIDABUZARLIK, default=QOIDABUZARLIK, max_length=100, blank=True, null=True)
    tarif = models.ForeignKey(Tarif, on_delete=models.SET_NULL, null=True)
    primech = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.nomer + ' ' + self.sabab


class AvtoKirish(models.Model):
    avto = models.ForeignKey(Avto, on_delete=models.CASCADE)
    kirish = models.DateTimeField(default=timezone.now)
    primech = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.avto.nomer + ' ' + str(self.kirish)


class AvtoChiqish(models.Model):
    avto = models.ForeignKey(Avto, on_delete=models.CASCADE)
    chiqish = models.DateTimeField(default=timezone.now)
    primech = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.avto.nomer + ' ' + str(self.chiqish)


class Oplata(models.Model):
    parking = models.ForeignKey(Parking, on_delete=models.CASCADE)
    sana = models.DateTimeField(default=timezone.now)
    avto = models.ForeignKey(Avto, on_delete=models.CASCADE)
    summa = models.FloatField(default=0.0, blank=True, null=True)
    ostatok = models.FloatField(default=0.0, blank=True, null=True)
    primech = models.CharField(max_length=255, blank=True, null=True)


class Ruxsat(models.Model):
    parking = models.ForeignKey(Parking, on_delete=models.CASCADE)
    avto = models.ForeignKey(Avto, on_delete=models.CASCADE)
    sana = models.DateTimeField(default=timezone.now)
    ruxsat_fio = models.CharField(max_length=100, blank=True, null=True)
    primech = models.CharField(max_length=255, blank=True, null=True)


class Hikvision(models.Model):
    token = models.CharField(max_length=50, blank=True, null=True)
    expireTime = models.DateTimeField(blank=True, null=True, verbose_name="Expire time")
    areaDomain = models.CharField(max_length=50, blank=True, null=True)
    objects: models.Manager['Hikvision']


class Device_status(models.Model):
    deviceSerial = models.CharField(max_length=50, blank=True, null=True)
    status = models.CharField(default='offline', max_length=10, blank=True, null=True)
    updated = models.DateTimeField(auto_now_add=True)
    objects: models.Manager['Device_status']


class Polzovatel(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    login = models.CharField(max_length=100, blank=True, null=True)    
    parking = models.ForeignKey(Parking, on_delete=models.CASCADE, blank=True, null=True)
    parol = models.CharField(max_length=50, blank=True, null=True)
    isactive = models.BooleanField(default=True)
    objects: models.Manager['Polzovatel']

    def __str__(self):
        return self.login or str(self.user)
    
    class Meta:
        verbose_name = 'Polzovatel'
        verbose_name_plural = 'Polzovatel'


class VIPNomer(models.Model):
    parking = models.ForeignKey(Parking, on_delete=models.CASCADE, related_name='vip_nomers')
    nomer = models.CharField(max_length=20, verbose_name='Номер автомобиля')
    primech = models.CharField(max_length=255, blank=True, null=True, verbose_name='Примечание')
    created = models.DateTimeField(auto_now_add=True)
    objects: models.Manager['VIPNomer']

    def __str__(self):
        return f"VIP: {self.nomer} ({self.parking.nomi})"

    class Meta:
        verbose_name = 'VIP номер'
        verbose_name_plural = 'VIP номера'
        unique_together = ['parking', 'nomer']


class GlobalVIPNomer(models.Model):
    pattern = models.CharField(max_length=20, unique=True, verbose_name='Паттерн номера (суффикс или полный)')
    primech = models.CharField(max_length=255, blank=True, null=True, verbose_name='Примечание')
    created = models.DateTimeField(auto_now_add=True)
    objects: models.Manager['GlobalVIPNomer']

    def __str__(self):
        return f"GlobalVIP: {self.pattern}"

    class Meta:
        verbose_name = 'Глобальный VIP номер'
        verbose_name_plural = 'Глобальные VIP номера'


class PaidParkingTarif(models.Model):
    parking = models.ForeignKey(Parking, on_delete=models.CASCADE, related_name='paid_tarifs')
    from_minutes = models.IntegerField(verbose_name='От (минут)')
    to_minutes = models.IntegerField(verbose_name='До (минут)')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена (сум)')
    label = models.CharField(max_length=100, blank=True, null=True, verbose_name='Метка')

    def __str__(self):
        return f"{self.parking.nomi}: {self.from_minutes}-{self.to_minutes} мин → {self.price} сум"

    class Meta:
        ordering = ['from_minutes']
        verbose_name = 'Тариф платной парковки'
        verbose_name_plural = 'Тарифы платной парковки'


class ParkingSession(models.Model):
    """
    Модель для автоматической работы камер на штрафстоянке.
    Отслеживает сессии пребывания автомобилей от въезда до выезда.
    Работает через функцию httphost с камерами.
    """
    STATUS_CHOICES = [
        ('ACTIVE', 'На стоянке'),
        ('EXITED', 'Выехал'),
    ]
    
    parking = models.ForeignKey(Parking, on_delete=models.CASCADE)
    nomer = models.CharField(max_length=20, verbose_name='Номер авто')
    
    # Времена
    entry_time = models.DateTimeField(null=True, blank=True, verbose_name='Время въезда')
    exit_time = models.DateTimeField(null=True, blank=True, verbose_name='Время выезда')
    
    # Статус и расчеты
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='ACTIVE')
    payment_status = models.CharField(
        max_length=10,
        choices=[('PENDING', 'Ожидает оплаты'), ('CONFIRMED', 'Оплачено')],
        default='PENDING',
        verbose_name='Статус оплаты'
    )
    payment_confirmed_at = models.DateTimeField(null=True, blank=True, verbose_name='Время подтверждения оплаты')
    payment_confirmed_by = models.ForeignKey(
        'auth.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='confirmed_payments',
        verbose_name='Кто подтвердил оплату'
    )
    payment_type = models.CharField(
        max_length=10,
        choices=[('CASH', 'Наличные'), ('CARD', 'Карта')],
        null=True, blank=True,
        verbose_name='Тип оплаты'
    )
    receipt_uid = models.CharField(
        max_length=255, null=True, blank=True,
        verbose_name='UID чека (SmartPOS)'
    )
    calculated_amount = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        null=True, 
        blank=True,
        verbose_name='Рассчитанная сумма'
    )
    
    # Устройства
    entry_device_serial = models.CharField(
        max_length=50, 
        null=True, 
        blank=True,
        verbose_name='Серийный номер устройства въезда'
    )
    exit_device_serial = models.CharField(
        max_length=50, 
        null=True, 
        blank=True,
        verbose_name='Серийный номер устройства выезда'
    )
    
    # Пути к изображениям и данные от камер
    entry_image_path = models.CharField(
        max_length=500, 
        null=True, 
        blank=True,
        verbose_name='Путь к фото въезда'
    )
    exit_image_path = models.CharField(
        max_length=500, 
        null=True, 
        blank=True,
        verbose_name='Путь к фото выезда'
    )
    
    # Уровень уверенности распознавания
    entry_confidence = models.FloatField(
        null=True, 
        blank=True,
        verbose_name='Уверенность распознавания въезда'
    )
    exit_confidence = models.FloatField(
        null=True, 
        blank=True,
        verbose_name='Уверенность распознавания выезда'
    )
    
    is_repeat = models.BooleanField(default=False, verbose_name='Повторный въезд')

    # Дополнительная информация
    notes = models.TextField(blank=True, null=True, verbose_name='Примечания')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    objects: models.Manager['ParkingSession']
    
    def calculate_days(self):
        """Рассчитывает количество дней пребывания"""
        if not self.entry_time:
            return 0
        end_time = self.exit_time or timezone.now()
        return (end_time.date() - self.entry_time.date()).days + 1
    
    def is_vip(self):
        from django.core.cache import cache
        # Локальный VIP (кеш 60с)
        vip_key = f'vip_map_{self.parking_id}'
        vip_map = cache.get(vip_key)
        if vip_map is None:
            vip_map = {
                n.upper(): (p or '')
                for n, p in VIPNomer.objects.filter(parking_id=self.parking_id).values_list(
                    'nomer', 'primech'
                )
            }
            cache.set(vip_key, vip_map, 60)
        if self.nomer.upper() in vip_map:
            return True
        # Глобальный VIP (кеш 300с, одна выборка на весь сервер)
        ps_key = f'parking_settings_{self.parking_id}'
        ps = cache.get(ps_key)
        if ps is None:
            try:
                ps = self.parking.settings
                cache.set(ps_key, ps, 120)
            except Exception:
                ps = None
        use_global = ps.use_global_vip if ps is not None else True
        if use_global:
            global_patterns = cache.get('global_vip_patterns')
            if global_patterns is None:
                global_patterns = list(
                    GlobalVIPNomer.objects.values_list('pattern', flat=True)
                )
                cache.set('global_vip_patterns', global_patterns, 300)
            nomer_upper = self.nomer.upper()
            for p in global_patterns:
                p_upper = p.upper()
                if nomer_upper == p_upper or nomer_upper.endswith(p_upper):
                    return True
        # Абонемент
        ref_date = self.entry_time.date() if self.entry_time else timezone.now().date()
        return Abonement.objects.filter(
            parking=self.parking,
            nomer__iexact=self.nomer,
            end_date__gte=ref_date
        ).exists()

    def get_abonement(self):
        ref_date = self.entry_time.date() if self.entry_time else timezone.now().date()
        return Abonement.objects.filter(
            parking=self.parking,
            nomer__iexact=self.nomer,
            end_date__gte=ref_date
        ).first()

    def is_blacklisted(self):
        # Global check — any parking's blacklist
        return Blacklist.objects.filter(nomer__iexact=self.nomer).exists()

    def calculate_amount(self):
        tag = f"[calc session={self.id} parking={self.parking_id} nomer={self.nomer}]"
        if self.is_vip():
            logger.info(f"{tag} → 0 (VIP)")
            return 0
        if self.is_repeat:
            logger.info(f"{tag} → 0 (повторный въезд)")
            return 0
        # No entry info → free if exit is outside work hours, otherwise charge first tariff
        if not self.entry_time:
            from django.core.cache import cache
            end_time_ne = self.exit_time or timezone.now()
            try:
                ps_key = f'parking_settings_{self.parking_id}'
                ps_ne = cache.get(ps_key)
                if ps_ne is None:
                    ps_ne = self.parking.settings
                    cache.set(ps_key, ps_ne, 120)
                if ps_ne.work_start and ps_ne.work_end and ps_ne.work_start != ps_ne.work_end:
                    exit_t_ne = end_time_ne.time()
                    if ps_ne.work_start <= ps_ne.work_end:
                        exit_in_ne = ps_ne.work_start <= exit_t_ne <= ps_ne.work_end
                    else:
                        exit_in_ne = exit_t_ne >= ps_ne.work_start or exit_t_ne <= ps_ne.work_end
                    if not exit_in_ne:
                        logger.info(f"{tag} → 0 (no entry_time, exit outside work hours: {exit_t_ne})")
                        return 0
            except Exception as e:
                logger.info(f"{tag} settings check skipped (no entry): {e}")
            tarif_key = f'tarifs_{self.parking_id}'
            tarifs = cache.get(tarif_key)
            if tarifs is None:
                tarifs = list(PaidParkingTarif.objects.filter(parking=self.parking).order_by('from_minutes'))
                cache.set(tarif_key, tarifs, 60)
            result = float(tarifs[0].price) if tarifs else 0
            logger.info(f"{tag} → {result} (no entry_time, first tariff)")
            return result
        # Повторный въезд: машина уже выезжала сегодня → бесплатно
        from django.core.cache import cache
        today = self.entry_time.date()
        rv_key = f'exited_today_{self.parking_id}_{self.nomer.upper()}_{today}'
        exited_today = cache.get(rv_key)
        if exited_today is None:
            exited_today = ParkingSession.objects.filter(
                parking=self.parking,
                nomer__iexact=self.nomer,
                status='EXITED',
                exit_time__date=today,
            ).exclude(pk=self.pk if self.pk else 0).exists()
            cache.set(rv_key, exited_today, 300)
        if exited_today:
            logger.info(f"{tag} → 0 (повторный въезд, уже выезжал сегодня)")
            return 0
        end_time = self.exit_time or timezone.now()
        duration_seconds = int((end_time - self.entry_time).total_seconds())
        duration_minutes = duration_seconds // 60
        # Working hours check — uses both entry and exit time
        try:
            ps_key = f'parking_settings_{self.parking_id}'
            ps = cache.get(ps_key)
            if ps is None:
                ps = self.parking.settings
                cache.set(ps_key, ps, 120)
            if ps.work_start and ps.work_end and ps.work_start != ps.work_end:
                entry_t = self.entry_time.time()
                exit_t = end_time.time()

                def _in_work(t):
                    if ps.work_start <= ps.work_end:
                        return ps.work_start <= t <= ps.work_end
                    return t >= ps.work_start or t <= ps.work_end  # overnight

                entry_in = _in_work(entry_t)
                exit_in = _in_work(exit_t)

                if not entry_in and not exit_in:
                    # Both outside work hours → free
                    logger.info(f"{tag} → 0 (both outside work hours: entry={entry_t}, exit={exit_t})")
                    return 0
                if not entry_in and exit_in:
                    # Entered before/after work hours, exits during work hours
                    # Recalculate duration from work_start to exit_time
                    from datetime import timedelta
                    exit_local = timezone.localtime(end_time) if timezone.is_aware(end_time) else end_time
                    ws_dt = exit_local.replace(
                        hour=ps.work_start.hour, minute=ps.work_start.minute,
                        second=0, microsecond=0
                    )
                    # Overnight shift: if work_start > work_end and exit is before work_end,
                    # work started the previous day
                    if ps.work_start > ps.work_end and exit_t <= ps.work_end:
                        ws_dt -= timedelta(days=1)
                    duration_minutes = max(1, int((exit_local - ws_dt).total_seconds() / 60))
                    logger.info(f"{tag} entry outside work hours, exit inside — duration from work_start={duration_minutes}min")
                elif entry_in and not exit_in:
                    # Entered during work hours, exits after work hours ended
                    # Cap duration at work_end — don't charge for time after closing
                    from datetime import timedelta
                    entry_local = self.entry_time
                    we_dt = entry_local.replace(
                        hour=ps.work_end.hour, minute=ps.work_end.minute,
                        second=0, microsecond=0
                    )
                    # Overnight shift: entry is in the evening (>= work_start) so work_end
                    # falls on the next calendar day
                    if ps.work_start > ps.work_end and entry_t >= ps.work_start:
                        we_dt += timedelta(days=1)
                    duration_minutes = max(1, int((we_dt - entry_local).total_seconds() / 60))
                    logger.info(f"{tag} entry inside work hours, exit outside — duration capped at work_end={duration_minutes}min")
        except Exception as e:
            logger.info(f"{tag} settings check skipped: {e}")
        tarif_key = f'tarifs_{self.parking_id}'
        tarifs = cache.get(tarif_key)
        if tarifs is None:
            tarifs = list(PaidParkingTarif.objects.filter(parking=self.parking).order_by('from_minutes'))
            cache.set(tarif_key, tarifs, 60)
        logger.info(f"{tag} duration={duration_minutes}min ({duration_seconds}s) tarifs={[(t.from_minutes, t.to_minutes, float(t.price)) for t in tarifs]}")
        if tarifs:
            # ≤10 sec: technical case (camera glitch / double-fire) → free
            if duration_seconds <= 10:
                logger.info(f"{tag} → 0 (technical: {duration_seconds}s ≤ 10s, camera glitch)")
                return 0
            # 10s–tariff_minimum: grace period → free (falls through to "below minimum" → 0)
            if duration_minutes > 1440:
                days = ceil(duration_minutes / 1440)
                result = days * float(tarifs[-1].price)
                logger.info(f"{tag} → {result} (multi-day)")
                return result
            for t in tarifs:
                if t.from_minutes <= duration_minutes <= t.to_minutes:
                    logger.info(f"{tag} → {t.price} (range {t.from_minutes}-{t.to_minutes})")
                    return float(t.price)
            applicable = [t for t in tarifs if t.from_minutes <= duration_minutes]
            if applicable:
                logger.info(f"{tag} → {applicable[-1].price} (fallback, no range matched)")
                return float(applicable[-1].price)
            logger.info(f"{tag} → 0 (duration {duration_minutes} below all tariff minimums)")
            return 0
        legacy = Tarif.objects.filter(parking=self.parking).first()
        if legacy and legacy.tarif:
            result = self.calculate_days() * float(legacy.tarif)
            logger.info(f"{tag} → {result} (legacy tarif)")
            return result
        logger.info(f"{tag} → 0 (no tarifs found)")
        return 0
    
    def save(self, *args, **kwargs):
        """Автоматически рассчитывает сумму при сохранении"""
        if self.status == 'EXITED' and self.calculated_amount is None:
            self.calculated_amount = self.calculate_amount()
        super().save(*args, **kwargs)
    
    def __str__(self):
        status_display = 'АКТИВЕН' if self.status == 'ACTIVE' else 'ВЫЕХАЛ'
        return f"{self.nomer} - {status_display} ({self.parking.nomi})"
    
    class Meta:
        verbose_name = 'Сессия пребывания'
        verbose_name_plural = 'Сессии пребывания'
        ordering = ['-entry_time']
        indexes = [
            models.Index(fields=['nomer', 'status']),
            models.Index(fields=['parking', 'status']),
            models.Index(fields=['entry_time']),
        ]


class ParkingSettings(models.Model):
    parking = models.OneToOneField(Parking, on_delete=models.CASCADE, related_name='settings')
    work_start = models.TimeField(null=True, blank=True, verbose_name='Начало работы')
    work_end = models.TimeField(null=True, blank=True, verbose_name='Конец работы')
    auto_close_days = models.IntegerField(default=0, verbose_name='Авто-закрытие (дней, 0=выкл)')
    print_receipt = models.BooleanField(default=False, verbose_name='Печатать чек')
    RECEIPT_DEVICE_CHOICES = [
        ('POS', 'POS принтер'),
        ('KKM', 'Кассовый аппарат (ККМ)'),
    ]
    receipt_device = models.CharField(
        max_length=10,
        choices=RECEIPT_DEVICE_CHOICES,
        null=True, blank=True,
        verbose_name='Устройство печати чека',
    )
    exit_window_seconds = models.IntegerField(default=10, verbose_name='Время показа окна выезда (сек)')
    exit_manual_close = models.BooleanField(default=False, verbose_name='Закрывать окно только по кнопке')
    use_global_vip = models.BooleanField(default=True, verbose_name='Пропускать из глобального VIP списка')
    objects: models.Manager['ParkingSettings']

    def __str__(self):
        return f"Настройки: {self.parking.nomi}"

    class Meta:
        verbose_name = 'Настройки парковки'
        verbose_name_plural = 'Настройки парковок'


class ParkingIntegration(models.Model):
    SMARTPOS = 'smartpos'
    INTEGRATION_CHOICES = [
        (SMARTPOS, 'SmartPOS'),
    ]
    parking = models.ForeignKey(Parking, on_delete=models.CASCADE, related_name='integrations', verbose_name='Парковка')
    type = models.CharField(max_length=50, choices=INTEGRATION_CHOICES, verbose_name='Тип интеграции')
    login = models.CharField(max_length=255, verbose_name='Логин')
    password = models.CharField(max_length=255, verbose_name='Пароль')
    config = models.JSONField(default=dict, blank=True, verbose_name='Конфигурация')
    is_active = models.BooleanField(default=True, verbose_name='Активна')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создана')

    def __str__(self):
        return f"{self.get_type_display()} — {self.parking.nomi}"

    class Meta:
        verbose_name = 'Интеграция'
        verbose_name_plural = 'Интеграции'


class UserProfile(models.Model):
    ADMIN = 'admin'
    VILOYAT = 'viloyat'
    SHAHAR = 'shahar'
    PARKING_ROLE = 'parking'
    ROLE_CHOICES = [
        (ADMIN, 'Администратор'),
        (VILOYAT, 'Вилоят'),
        (SHAHAR, 'Шаҳар/Туман'),
        (PARKING_ROLE, 'Парковка'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(choices=ROLE_CHOICES, max_length=20, default=PARKING_ROLE)
    viloyat = models.ForeignKey(Viloyat, null=True, blank=True, on_delete=models.SET_NULL)
    tumanshahar = models.ForeignKey(Tumanshahar, null=True, blank=True, on_delete=models.SET_NULL)
    objects: models.Manager['UserProfile']

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

    class Meta:
        verbose_name = 'Профиль пользователя'
        verbose_name_plural = 'Профили пользователей'


class Blacklist(models.Model):
    parking = models.ForeignKey(Parking, on_delete=models.CASCADE, related_name='blacklist')
    nomer = models.CharField(max_length=20, verbose_name='Номер авто')
    reason = models.CharField(max_length=255, blank=True, null=True, verbose_name='Причина')
    created = models.DateTimeField(auto_now_add=True)
    objects: models.Manager['Blacklist']

    def __str__(self):
        return f"ЧС: {self.nomer} ({self.parking.nomi})"

    class Meta:
        verbose_name = 'Чёрный список'
        verbose_name_plural = 'Чёрный список'
        unique_together = ['parking', 'nomer']


class Abonement(models.Model):
    TARIF_1M = '1M'
    TARIF_3M = '3M'
    TARIF_6M = '6M'
    TARIF_12M = '12M'
    TARIF_CHOICES = [
        (TARIF_1M, '1 Ойлик'),
        (TARIF_3M, '3 Ойлик'),
        (TARIF_6M, '6 Ойлик'),
        (TARIF_12M, 'Йиллик'),
    ]
    TARIF_PRICES = {
        TARIF_1M: 60000,
        TARIF_3M: 180000,
        TARIF_6M: 360000,
        TARIF_12M: 720000,
    }
    TARIF_MONTHS_MAP = {
        TARIF_1M: 1,
        TARIF_3M: 3,
        TARIF_6M: 6,
        TARIF_12M: 12,
    }

    parking = models.ForeignKey(Parking, on_delete=models.CASCADE, related_name='abonements')
    nomer = models.CharField(max_length=20, verbose_name='Номер авто')
    telefon = models.CharField(max_length=20, verbose_name='Телефон')
    tarif_type = models.CharField(max_length=5, choices=TARIF_CHOICES, verbose_name='Тариф')
    start_date = models.DateField(verbose_name='Дата начала')
    end_date = models.DateField(verbose_name='Дата конца', blank=True, null=True)
    summa = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Сумма оплаты', blank=True, null=True)
    created = models.DateTimeField(auto_now_add=True)
    objects: models.Manager['Abonement']

    @property
    def is_active(self):
        return self.end_date >= timezone.now().date()

    def save(self, *args, **kwargs):
        if not self.end_date:
            months = self.TARIF_MONTHS_MAP.get(self.tarif_type, 1)
            self.end_date = _add_months(self.start_date, months)
        if not self.summa:
            self.summa = self.TARIF_PRICES.get(self.tarif_type, 0)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nomer} ({self.get_tarif_type_display()}) — {self.parking.nomi}"

    class Meta:
        verbose_name = 'Абонемент'
        verbose_name_plural = 'Абонементы'
        ordering = ['-created']


class SmsLog(models.Model):
    STATUS_PENDING = 'PENDING'
    STATUS_SENT = 'SENT'
    STATUS_FAILED = 'FAILED'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Ожидает'),
        (STATUS_SENT, 'Отправлено'),
        (STATUS_FAILED, 'Ошибка'),
    ]
    abonement = models.ForeignKey(Abonement, on_delete=models.CASCADE, related_name='sms_logs')
    phone = models.CharField(max_length=20)
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_PENDING)
    error_message = models.TextField(blank=True, null=True)
    objects: models.Manager['SmsLog']

    def __str__(self):
        return f"SMS → {self.phone} [{self.status}]"

    class Meta:
        verbose_name = 'SMS Лог'
        verbose_name_plural = 'SMS Логи'
        ordering = ['-sent_at']
