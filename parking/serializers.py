from rest_framework import serializers
from .models import *


class ViloyatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Viloyat
        fields = '__all__'


class TumanshaharSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tumanshahar
        fields = '__all__'


class TipAvtoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipAvto
        fields = '__all__'


class ModelAvtoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ModelAvto
        fields = '__all__'


class ParkingSerializer(serializers.ModelSerializer):
    viloyat_nomi = serializers.CharField(source='viloyat.viloyat', read_only=True)
    tumanshahar_nomi = serializers.CharField(source='tumanshahar.tumanshahar', read_only=True)

    class Meta:
        model = Parking
        fields = ['id', 'nomi', 'viloyat', 'viloyat_nomi', 'tumanshahar', 'tumanshahar_nomi', 
                 'adres', 'telefon', 'direktor', 'isactive', 'primech', 'user']


class AvtoSerializer(serializers.ModelSerializer):
    tip_nomi = serializers.CharField(source='tip.tip', read_only=True)
    modelavto_nomi = serializers.CharField(source='modelavto.modelavto', read_only=True)
    tarif_nomi = serializers.CharField(source='tarif.tarif_type', read_only=True)

    class Meta:
        model = Avto
        fields = ['id', 'parking', 'sana', 'nomer', 'tip', 'tip_nomi', 'modelavto', 'modelavto_nomi',
                 'markaavto', 'xolati', 'yoqilgi', 'xaydovchi_fio', 'olib_keldi', 'sabab', 'tarif', 'tarif_nomi', 'primech']


class AvtoKirishSerializer(serializers.ModelSerializer):
    class Meta:
        model = AvtoKirish
        fields = '__all__'


class AvtoChiqishSerializer(serializers.ModelSerializer):
    class Meta:
        model = AvtoChiqish
        fields = '__all__'


class OplataSerializer(serializers.ModelSerializer):
    nomer = serializers.CharField(source='avto.nomer', read_only=True)
    
    class Meta:
        model = Oplata
        fields = ['id', 'parking', 'sana', 'avto', 'nomer', 'summa', 'ostatok', 'primech']


# DevicesSerializer перемещен ниже с обновленной логикой


class TarifSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tarif
        fields = '__all__'


class PaidParkingTarifSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaidParkingTarif
        fields = ['id', 'parking', 'from_minutes', 'to_minutes', 'price', 'label']


class VIPNomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = VIPNomer
        fields = ['id', 'parking', 'nomer', 'primech', 'created']
        read_only_fields = ['created']

    def validate_nomer(self, value):
        return value.replace(' ', '').upper()

    def validate(self, attrs):
        attrs = super().validate(attrs)
        parking = attrs.get('parking') or (self.instance.parking if self.instance else None)
        nomer = attrs.get('nomer')
        if parking and nomer:
            qs = VIPNomer.objects.filter(parking=parking, nomer=nomer)
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError({'nomer': f'Номер «{nomer}» уже есть в VIP-списке.'})
        return attrs


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['id', 'user', 'role', 'viloyat', 'tumanshahar']


class PolzovatelSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source='user.username', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    user_first_name = serializers.CharField(source='user.first_name', read_only=True)
    user_last_name = serializers.CharField(source='user.last_name', read_only=True)
    parking_nomi = serializers.CharField(source='parking.nomi', read_only=True, allow_null=True)
    user_groups = serializers.SerializerMethodField()
    role = serializers.SerializerMethodField()
    role_viloyat_id = serializers.SerializerMethodField()
    role_tumanshahar_id = serializers.SerializerMethodField()

    class Meta:
        model = Polzovatel
        fields = ['id', 'user', 'user_username', 'user_email', 'user_first_name', 'user_last_name',
                 'login', 'parking', 'parking_nomi', 'parol', 'isactive', 'user_groups',
                 'role', 'role_viloyat_id', 'role_tumanshahar_id']

    def get_user_groups(self, obj):
        return list(obj.user.groups.values_list('name', flat=True))

    def get_role(self, obj):
        try:
            return obj.user.profile.role
        except Exception:
            return UserProfile.PARKING_ROLE

    def get_role_viloyat_id(self, obj):
        try:
            return obj.user.profile.viloyat_id
        except Exception:
            return None

    def get_role_tumanshahar_id(self, obj):
        try:
            return obj.user.profile.tumanshahar_id
        except Exception:
            return None


class RuxsatSerializer(serializers.ModelSerializer):
    nomer = serializers.CharField(source='avto.nomer', read_only=True)
    tip_nomi = serializers.CharField(source='avto.tip.tip', read_only=True)
    modelavto_nomi = serializers.CharField(source='avto.modelavto.modelavto', read_only=True)

    class Meta:
        model = Ruxsat
        fields = ['id', 'parking', 'avto', 'nomer', 'tip_nomi', 'modelavto_nomi',
                 'sana', 'ruxsat_fio', 'primech']


class AvtoChiqishDetailSerializer(serializers.ModelSerializer):
    nomer = serializers.CharField(source='avto.nomer', read_only=True)
    tip_nomi = serializers.CharField(source='avto.tip.tip', read_only=True)
    modelavto_nomi = serializers.CharField(source='avto.modelavto.modelavto', read_only=True)
    ruxsat_fio = serializers.SerializerMethodField()
    
    class Meta:
        model = AvtoChiqish
        fields = ['id', 'avto', 'nomer', 'tip_nomi', 'modelavto_nomi', 
                 'chiqish', 'ruxsat_fio', 'primech']
    
    def get_ruxsat_fio(self, obj):
        ruxsat = Ruxsat.objects.filter(avto=obj.avto).first()
        return ruxsat.ruxsat_fio if ruxsat else None


class ParkingSessionSerializer(serializers.ModelSerializer):
    parking = serializers.CharField(source='parking.nomi', read_only=True)
    days = serializers.SerializerMethodField()
    current_amount = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_vip = serializers.SerializerMethodField()
    vip_primech = serializers.SerializerMethodField()
    is_blacklisted = serializers.SerializerMethodField()
    is_abonent = serializers.SerializerMethodField()
    abonent_tarif = serializers.SerializerMethodField()

    def _get_abonement(self, obj):
        ab_map = self.context.get('abonement_map')
        if ab_map is not None:
            ab = ab_map.get(obj.nomer.upper())
            if ab:
                ref = obj.entry_time.date() if obj.entry_time else self.context.get('today_date')
                return ab if ab.end_date >= ref else None
            return None
        return obj.get_abonement()

    def get_vip_primech(self, obj):
        vip_map = self.context.get('vip_map')
        if vip_map is not None:
            note = (vip_map.get(obj.nomer.upper()) or '').strip()
            return note or None
        note = (
            VIPNomer.objects.filter(parking_id=obj.parking_id, nomer__iexact=obj.nomer)
            .values_list('primech', flat=True)
            .first()
        )
        return (note or '').strip() or None

    def get_is_vip(self, obj):
        vip_map = self.context.get('vip_map')
        if vip_map is not None:
            if obj.nomer.upper() in vip_map:
                return True
            return self._get_abonement(obj) is not None
        return obj.is_vip()

    def get_is_blacklisted(self, obj):
        bl_set = self.context.get('blacklist_set')
        if bl_set is not None:
            return obj.nomer.upper() in bl_set
        return obj.is_blacklisted()

    def get_is_abonent(self, obj):
        return self._get_abonement(obj) is not None

    def get_abonent_tarif(self, obj):
        ab = self._get_abonement(obj)
        return ab.get_tarif_type_display() if ab else None

    class Meta:
        model = ParkingSession
        fields = [
            'id', 'parking', 'nomer', 'is_vip', 'vip_primech', 'is_blacklisted', 'is_abonent', 'abonent_tarif',
            'entry_time', 'exit_time', 'status', 'status_display',
            'payment_status', 'payment_confirmed_at', 'payment_confirmed_by',
            'calculated_amount', 'current_amount', 'days',
            'entry_device_serial', 'exit_device_serial',
            'entry_image_path', 'exit_image_path',
            'entry_confidence', 'exit_confidence',
            'is_repeat', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'calculated_amount', 'payment_confirmed_at', 'payment_confirmed_by']

    def get_days(self, obj):
        return obj.calculate_days()

    def get_current_amount(self, obj):
        # For exited sessions amount is already stored
        if obj.status == 'EXITED' and obj.calculated_amount is not None:
            return float(obj.calculated_amount)
        # For active sessions use pre-fetched tarifs when available
        tarifs = self.context.get('tarifs')
        if tarifs is not None and self.get_is_vip(obj):
            return 0
        if tarifs is not None and obj.entry_time:
            from math import ceil
            from django.utils import timezone
            end_time = obj.exit_time or timezone.now()
            duration_minutes = int((end_time - obj.entry_time).total_seconds() / 60)
            if tarifs:
                if duration_minutes > 1440:
                    days = ceil(duration_minutes / 1440)
                    return days * float(tarifs[-1].price)
                for t in tarifs:
                    if t.from_minutes <= duration_minutes <= t.to_minutes:
                        return float(t.price)
                applicable = [t for t in tarifs if t.from_minutes <= duration_minutes]
                if applicable:
                    return float(applicable[-1].price)
            return 0
        return obj.calculate_amount()


class BlacklistSerializer(serializers.ModelSerializer):
    parking_nomi = serializers.CharField(source='parking.nomi', read_only=True)

    class Meta:
        model = Blacklist
        fields = ['id', 'parking', 'parking_nomi', 'nomer', 'reason', 'created']
        read_only_fields = ['created']


class ParkingSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ParkingSettings
        fields = [
            'id', 'parking', 'work_start', 'work_end', 'auto_close_days',
            'print_receipt', 'receipt_device',
            'exit_window_seconds', 'exit_manual_close', 'use_global_vip',
        ]


class DevicesSerializer(serializers.ModelSerializer):
    parking_nomi = serializers.CharField(source='parking.nomi', read_only=True)
    device_direction_display = serializers.CharField(source='get_device_direction_display', read_only=True)

    class Meta:
        model = Devices
        fields = [
            'id', 'parking', 'parking_nomi', 'macadress', 'serial', 'kod',
            'device_type', 'device_direction', 'device_direction_display',
            'primech', 'created'
        ]


class AbonementSerializer(serializers.ModelSerializer):
    parking_nomi = serializers.CharField(source='parking.nomi', read_only=True)
    tarif_label = serializers.CharField(source='get_tarif_type_display', read_only=True)
    is_active = serializers.SerializerMethodField()
    summa_display = serializers.SerializerMethodField()

    def get_is_active(self, obj):
        return obj.is_active

    def get_summa_display(self, obj):
        return int(obj.summa) if obj.summa else 0

    class Meta:
        model = Abonement
        fields = [
            'id', 'parking', 'parking_nomi', 'nomer', 'telefon',
            'tarif_type', 'tarif_label', 'start_date', 'end_date',
            'summa', 'summa_display', 'is_active', 'created'
        ]
        read_only_fields = ['end_date', 'summa', 'created']


class SmsLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = SmsLog
        fields = ['id', 'abonement', 'phone', 'message', 'sent_at', 'status', 'error_message']
        read_only_fields = ['sent_at']


class ParkingIntegrationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ParkingIntegration
        fields = ['id', 'parking', 'type', 'login', 'password', 'config', 'is_active', 'created_at']
        read_only_fields = ['created_at']
        extra_kwargs = {'password': {'write_only': False}}


class GlobalVIPNomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = GlobalVIPNomer
        fields = ['id', 'pattern', 'primech', 'created']
        read_only_fields = ['created']
