from django.contrib import admin
from .models import (
    Viloyat, Tumanshahar, TipAvto, ModelAvto,
    Parking, Tarif, Devices,
    Avto, AvtoKirish, AvtoChiqish, Oplata, Ruxsat,
    Hikvision, Device_status, Polzovatel,
    VIPNomer, GlobalVIPNomer, PaidParkingTarif, ParkingSession,
    ParkingSettings, UserProfile, Blacklist, Abonement, SmsLog,
    ParkingIntegration,
)


@admin.register(Viloyat)
class ViloyatAdmin(admin.ModelAdmin):
    list_display = ['id', 'viloyat']
    search_fields = ['viloyat']


@admin.register(Tumanshahar)
class TumanshaharAdmin(admin.ModelAdmin):
    list_display = ['id', 'tumanshahar', 'viloyat']
    list_filter = ['viloyat']
    search_fields = ['tumanshahar']


@admin.register(TipAvto)
class TipAvtoAdmin(admin.ModelAdmin):
    list_display = ['id', 'tip', 'primech']
    search_fields = ['tip']


@admin.register(ModelAvto)
class ModelAvtoAdmin(admin.ModelAdmin):
    list_display = ['id', 'modelavto', 'primech']
    search_fields = ['modelavto']


class ParkingIntegrationInline(admin.TabularInline):
    model = ParkingIntegration
    extra = 0
    fields = ['type', 'login', 'password', 'config', 'is_active']


@admin.register(Parking)
class ParkingAdmin(admin.ModelAdmin):
    list_display = ['id', 'nomi', 'user', 'viloyat', 'tumanshahar', 'direktor', 'telefon', 'isactive']
    list_filter = ['isactive', 'viloyat']
    search_fields = ['nomi', 'direktor', 'telefon']
    list_editable = ['isactive']
    raw_id_fields = ['user']
    inlines = [ParkingIntegrationInline]


@admin.register(Tarif)
class TarifAdmin(admin.ModelAdmin):
    list_display = ['id', 'parking', 'tarif_type', 'tarif', 'primech']
    list_filter = ['parking']
    search_fields = ['tarif_type']


@admin.register(Devices)
class DevicesAdmin(admin.ModelAdmin):
    list_display = ['id', 'parking', 'serial', 'macadress', 'device_type', 'device_direction', 'kod', 'created']
    list_filter = ['parking', 'device_type', 'device_direction']
    search_fields = ['serial', 'macadress', 'kod']
    list_editable = ['device_direction', 'device_type']


@admin.register(Avto)
class AvtoAdmin(admin.ModelAdmin):
    list_display = ['id', 'nomer', 'parking', 'sana', 'tip', 'modelavto', 'xolati', 'sabab']
    list_filter = ['parking', 'xolati', 'sabab', 'yoqilgi']
    search_fields = ['nomer', 'markaavto', 'xaydovchi_fio']
    date_hierarchy = 'sana'


@admin.register(AvtoKirish)
class AvtoKirishAdmin(admin.ModelAdmin):
    list_display = ['id', 'avto', 'kirish', 'primech']
    search_fields = ['avto__nomer']
    date_hierarchy = 'kirish'


@admin.register(AvtoChiqish)
class AvtoChiqishAdmin(admin.ModelAdmin):
    list_display = ['id', 'avto', 'chiqish', 'primech']
    search_fields = ['avto__nomer']
    date_hierarchy = 'chiqish'


@admin.register(Oplata)
class OplataAdmin(admin.ModelAdmin):
    list_display = ['id', 'parking', 'avto', 'sana', 'summa', 'ostatok']
    list_filter = ['parking']
    search_fields = ['avto__nomer']
    date_hierarchy = 'sana'


@admin.register(Ruxsat)
class RuxsatAdmin(admin.ModelAdmin):
    list_display = ['id', 'parking', 'avto', 'sana', 'ruxsat_fio']
    list_filter = ['parking']
    search_fields = ['avto__nomer', 'ruxsat_fio']
    date_hierarchy = 'sana'


@admin.register(Hikvision)
class HikvisionAdmin(admin.ModelAdmin):
    list_display = ['id', 'token', 'areaDomain', 'expireTime']


@admin.register(Device_status)
class DeviceStatusAdmin(admin.ModelAdmin):
    list_display = ['id', 'deviceSerial', 'status', 'updated']
    list_filter = ['status']
    search_fields = ['deviceSerial']


@admin.register(Polzovatel)
class PolzovatelAdmin(admin.ModelAdmin):
    list_display = ['id', 'login', 'user', 'parking', 'isactive']
    list_filter = ['isactive', 'parking']
    search_fields = ['login', 'user__username']
    list_editable = ['isactive']
    raw_id_fields = ['user']


@admin.register(VIPNomer)
class VIPNomerAdmin(admin.ModelAdmin):
    list_display = ['id', 'nomer', 'parking', 'created', 'primech']
    list_filter = ['parking']
    search_fields = ['nomer']


@admin.register(GlobalVIPNomer)
class GlobalVIPNomerAdmin(admin.ModelAdmin):
    list_display = ['id', 'pattern', 'primech', 'created']
    search_fields = ['pattern', 'primech']


@admin.register(PaidParkingTarif)
class PaidParkingTarifAdmin(admin.ModelAdmin):
    list_display = ['id', 'parking', 'label', 'from_minutes', 'to_minutes', 'price']
    list_filter = ['parking']
    ordering = ['parking', 'from_minutes']


@admin.register(ParkingSession)
class ParkingSessionAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'nomer', 'parking', 'status', 'payment_status',
        'entry_time', 'exit_time', 'calculated_amount',
        'entry_confidence', 'entry_device_serial',
    ]
    list_filter = ['parking', 'status', 'payment_status']
    search_fields = ['nomer', 'entry_device_serial', 'exit_device_serial']
    date_hierarchy = 'entry_time'
    list_editable = ['status', 'payment_status']
    readonly_fields = ['created_at', 'updated_at', 'calculated_amount']
    fieldsets = (
        ('Основное', {
            'fields': ('parking', 'nomer', 'status', 'notes')
        }),
        ('Въезд', {
            'fields': ('entry_time', 'entry_device_serial', 'entry_image_path', 'entry_confidence')
        }),
        ('Выезд', {
            'fields': ('exit_time', 'exit_device_serial', 'exit_image_path', 'exit_confidence')
        }),
        ('Оплата', {
            'fields': ('payment_status', 'payment_type', 'calculated_amount',
                       'payment_confirmed_at', 'payment_confirmed_by', 'receipt_uid')
        }),
        ('Служебное', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ParkingSettings)
class ParkingSettingsAdmin(admin.ModelAdmin):
    list_display = ['parking', 'work_start', 'work_end', 'auto_close_days', 'print_receipt', 'receipt_device']
    search_fields = ['parking__nomi']
    fieldsets = [
        (None, {'fields': ['parking', 'work_start', 'work_end', 'auto_close_days']}),
        ('Печать чека', {'fields': ['print_receipt', 'receipt_device']}),
    ]


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'viloyat', 'tumanshahar']
    list_filter = ['role', 'viloyat']
    search_fields = ['user__username', 'user__first_name', 'user__last_name']
    raw_id_fields = ['user']


@admin.register(Blacklist)
class BlacklistAdmin(admin.ModelAdmin):
    list_display = ['id', 'nomer', 'parking', 'reason', 'created']
    list_filter = ['parking']
    search_fields = ['nomer', 'reason']
    date_hierarchy = 'created'


class SmsLogInline(admin.TabularInline):
    model = SmsLog
    extra = 0
    readonly_fields = ['phone', 'message', 'sent_at', 'status', 'error_message']
    can_delete = False


@admin.register(Abonement)
class AbonementAdmin(admin.ModelAdmin):
    list_display = ['id', 'nomer', 'parking', 'tarif_type', 'start_date', 'end_date', 'summa', 'is_active', 'created']
    list_filter = ['parking', 'tarif_type']
    search_fields = ['nomer', 'telefon']
    date_hierarchy = 'created'
    readonly_fields = ['end_date', 'summa', 'created']
    inlines = [SmsLogInline]

    @admin.display(boolean=True, description='Активен')
    def is_active(self, obj):
        return obj.is_active


@admin.register(SmsLog)
class SmsLogAdmin(admin.ModelAdmin):
    list_display = ['id', 'phone', 'abonement', 'status', 'sent_at']
    list_filter = ['status']
    search_fields = ['phone', 'abonement__nomer']
    date_hierarchy = 'sent_at'
    readonly_fields = ['phone', 'message', 'sent_at', 'abonement']
