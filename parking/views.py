import logging
import os
import uuid
from datetime import datetime
from xml.etree.ElementTree import ParseError

from django.http import JsonResponse, HttpResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from rest_framework.decorators import api_view, permission_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView

from parking_app import settings
from .models import *
from .serializers import *
from .payment_confirmation import confirm_session_payment
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.http import require_http_methods
import json
import xml.etree.ElementTree as ET
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.db.models import Q
import requests
from django.utils import timezone
from django.contrib.auth.models import Group, User
from django.http import HttpResponseRedirect
from rest_framework.permissions import IsAuthenticated
from django.utils.dateparse import parse_date
from datetime import timedelta
from django.db import models

logger = logging.getLogger(__name__)


def manage_user_groups(user, has_maydon):
    """
    Управляет группами пользователя в зависимости от наличия штрафной площадки
    """
    try:
        owner_group, created = Group.objects.get_or_create(name='owner')
        
        if has_maydon:
            # Если у пользователя есть площадка, добавляем в группу owner
            if not user.groups.filter(name='owner').exists():
                user.groups.add(owner_group)
                logger.info(f'User {user.username} added to owner group')
        else:
            # Если у пользователя нет площадки, убираем из группы owner
            if user.groups.filter(name='owner').exists():
                user.groups.remove(owner_group)
                logger.info(f'User {user.username} removed from owner group')
    except Exception as e:
        logger.error(f'Error managing groups for user {user.username}: {str(e)}')


@api_view(['GET'])
@permission_classes([AllowAny])
def list_viloyat(request):
    items = Viloyat.objects.values('id', 'viloyat')  # Возвращаем нужные поля
    return JsonResponse(list(items), safe=False)

@api_view(['GET'])
@permission_classes([AllowAny])
def list_tumanshahar(request):
    viloyat_id = request.GET.get('viloyat')  # Получаем параметр из строки запроса
    if not viloyat_id:
        return Response({"error": "Parameter 'viloyat' is required."}, status=400)
    items = Tumanshahar.objects.filter(viloyat=viloyat_id)
    serializer = TumanshaharSerializer(items, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def list_tumanshaharall(request):
    items = Tumanshahar.objects.all()
    serializer = TumanshaharSerializer(items, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def list_tipavto(request):
    """Получить список типов автомобилей"""
    items = TipAvto.objects.all()
    serializer = TipAvtoSerializer(items, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def list_modelavto(request):
    """Получить список моделей автомобилей"""
    items = ModelAvto.objects.all()
    serializer = ModelAvtoSerializer(items, many=True)
    return Response(serializer.data)





# CRUD для Parking
@api_view(['GET'])
@permission_classes([AllowAny])
def list_jarima_maydon(request):
    items = Parking.objects.all()
    serializer = ParkingSerializer(items, many=True)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([AllowAny])
def create_jarima_maydon(request):
    serializer = ParkingSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([AllowAny])
def retrieve_jarima_maydon(request, pk):
    try:
        item = Parking.objects.get(pk=pk)
    except Parking.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    serializer = ParkingSerializer(item)
    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([AllowAny])
def update_jarima_maydon(request, pk):
    try:
        item = Parking.objects.get(pk=pk)
    except Parking.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    serializer = ParkingSerializer(item, data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
@permission_classes([AllowAny])
def delete_jarima_maydon(request, pk):
    try:
        item = Parking.objects.get(pk=pk)
    except Parking.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    item.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)

# Аналогичные представления создайте для остальных моделей (Avto, AvtoKirish, AvtoChiqish, Oplata)

@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
@csrf_exempt
def jarima_maydon_list_create(request):
    if request.method == 'GET':
        items = Parking.objects.all()
        serializer = ParkingSerializer(items, many=True)
        data = serializer.data

        from django.db.models import Count
        today = datetime.now().date()
        entries_by_parking = {
            row['parking']: row['n']
            for row in ParkingSession.objects.filter(entry_time__date=today)
                .values('parking').annotate(n=Count('id'))
        }
        exits_by_parking = {
            row['parking']: row['n']
            for row in ParkingSession.objects.filter(exit_time__date=today)
                .values('parking').annotate(n=Count('id'))
        }
        for item in data:
            item['entries_today'] = entries_by_parking.get(item['id'], 0)
            item['exits_today'] = exits_by_parking.get(item['id'], 0)

        return Response(data)

    if request.method == 'POST':
        print(request.data)
        serializer = ParkingSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
            print(serializer.errors)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    return None


@api_view(['PUT', 'DELETE'])
@permission_classes([AllowAny])
def jarima_maydon_update_delete(request, pk):
    try:
        item = Parking.objects.get(pk=pk)
    except Parking.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'PUT':
        serializer = ParkingSerializer(item, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'DELETE':
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    return None


@permission_classes([AllowAny])
def jarima_maydon_view(request):
    return render(request, 'jarima_maydon.html')

@ensure_csrf_cookie
@require_http_methods(["GET"])
@ensure_csrf_cookie
def login_page(request):
    """Render the login page."""
    return render(request, 'login.html')

@require_http_methods(["POST"])
def login_api(request):
    """Handle login API requests."""
    try:
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return JsonResponse({
                'message': 'Please provide both username and password'
            }, status=400)
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            # Определяем куда редиректить (по ролям/группам)
            if user.is_superuser or user.is_staff:
                redirect_url = '/dashboard/'
            elif is_regional_user(user):
                redirect_url = '/regional-dashboard/'
            elif is_owner(user):
                redirect_url = '/owner-dashboard/'
            else:
                redirect_url = '/login/'
            return JsonResponse({
                'message': 'Login successful',
                'redirect_url': redirect_url,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name
                }
            })
        else:
            return JsonResponse({
                'message': 'Invalid username or password'
            }, status=401)
            
    except json.JSONDecodeError:
        return JsonResponse({
            'message': 'Invalid JSON data'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'message': str(e)
        }, status=500)


def save_image(image_file, original_filename, subfolder=''):
    upload_dir = os.path.join(settings.MEDIA_ROOT, 'anpr_images', subfolder) if subfolder else os.path.join(settings.MEDIA_ROOT, 'anpr_images')
    os.makedirs(upload_dir, exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    unique_id = str(uuid.uuid4())[:8]
    new_filename = f'anpr_{timestamp}_{unique_id}.jpg'
    file_path = os.path.join(upload_dir, new_filename)

    raw = b''.join(image_file.chunks())
    try:
        from PIL import Image
        import io
        img = Image.open(io.BytesIO(raw))
        img = img.convert('RGB')
        if max(img.width, img.height) > 800:
            img.thumbnail((800, 800), Image.LANCZOS)
        img.save(file_path, 'JPEG', quality=50, optimize=True)
    except Exception:
        with open(file_path, 'wb') as f:
            f.write(raw)

    return os.path.join('anpr_images', subfolder, new_filename) if subfolder else os.path.join('anpr_images', new_filename)


class ANPRDataView(APIView):
    authentication_classes = []
    permission_classes = []
    
    def get_parsers(self):
        return [MultiPartParser(), FormParser()]

    def _find_text(self, element, ns, *tag_names):
        for tag in tag_names:
            node = element.find(f'.//ns:{tag}', ns)
            if node is not None:
                return node.text
        return None

    def extract_serial_from_uuid(self, device_uuid):
        """
        Извлекает серийный номер из deviceUUID
        Ищет известные серийные номера в строке deviceUUID
        """
        if not device_uuid:
            return None
            
        # Список известных серийных номеров из базы данных
        known_serials = [

        ]
        
        # Ищем совпадения с известными серийными номерами
        for serial in known_serials:
            if serial in device_uuid:
                return serial
        
        # Если не найдено совпадение, используем старую логику (последние 9 символов)
        return device_uuid[-9:] if len(device_uuid) >= 9 else device_uuid

    @csrf_exempt
    def post(self, request, *args, **kwargs):
        # logger.warning("[HIKVISION START REQUEST]**************************")
        # logger.warning(f"[HIKVISION] REQUEST: {request.body.decode('utf-8', errors='ignore')}")
        # logger.warning("[HIKVISION END REQUEST]**************************")
        logger.info("[ANPR] ===== Новый запрос =====")
        logger.info(f"[ANPR] Content-Type: {request.META.get('CONTENT_TYPE', '')}")
        logger.info(f"[ANPR] FILES keys: {list(request.FILES.keys())}")
        logger.info(f"[ANPR] POST keys: {list(request.POST.keys())}")

        # Heartbeat от камеры — распознаём устройство и возвращаем 200
        heartbeat_file = request.FILES.get('heartBeat')
        if heartbeat_file:
            try:
                hb_xml = heartbeat_file.read().decode('utf-8', errors='ignore')
                logger.info(f"[ANPR] Heartbeat XML: {hb_xml}")
                root_hb = ET.fromstring(hb_xml)
                ns_uri = root_hb.tag.split('}')[0].strip('{') if '}' in root_hb.tag else ''
                ns_hb = {'ns': ns_uri} if ns_uri else {}
                prefix = 'ns:' if ns_uri else ''

                def _hb(tag):
                    node = root_hb.find(f'.//{prefix}{tag}', ns_hb)
                    return node.text if node is not None else None

                mac = _hb('macAddress')
                ip = _hb('ipAddress')
                uuid_val = _hb('UUID') or _hb('deviceUUID')
                serial = self.extract_serial_from_uuid(uuid_val) if uuid_val else None

                # Попытаемся найти устройство в БД
                device_info = 'неизвестно'
                if mac:
                    mac_norm = mac.lower().replace('-', ':').replace('.', ':')
                    dev = Devices.objects.filter(macadress__iexact=mac_norm).first()
                    if dev:
                        device_info = f"#{dev.pk} {dev.serial} ({dev.get_device_direction_display()})"
                elif serial:
                    dev = Devices.objects.filter(serial__iexact=serial).first()
                    if dev:
                        device_info = f"#{dev.pk} {dev.serial} ({dev.get_device_direction_display()})"

                logger.info(
                    f"[ANPR] Heartbeat от устройства {device_info} | "
                    f"mac={mac} ip={ip} serial={serial}"
                )
            except Exception as e:
                logger.warning(f"[ANPR] Не удалось разобрать heartbeat XML: {e}")
            return Response({'status': 'ok', 'message': 'heartbeat received'}, status=status.HTTP_200_OK)

        try:
            anpr_data = {}
            saved_images = []

            xml_data = None

            # Вариант 1: XML как файл в multipart (Hikvision: anpr.xml, MoveDetection.xml и др.)
            xml_file = request.FILES.get('anpr.xml')
            if not xml_file:
                for _key, _f in request.FILES.items():
                    if _key.lower().endswith('.xml'):
                        xml_file = _f
                        logger.info(f"[ANPR] XML получен из FILES['{_key}']")
                        break
            if xml_file:
                try:
                    xml_data = xml_file.read().decode('utf-8')
                    logger.info(f"[ANPR] XML получен из FILES['anpr.xml'], длина={len(xml_data)}")
                except UnicodeDecodeError:
                    logger.error("[ANPR] Не удалось декодировать anpr.xml как UTF-8")
                    raise ParseError('Unable to decode anpr.xml')
            else:
                # Вариант 2: чистый XML или текст в теле запроса
                try:
                    raw = request.body
                    if raw:
                        xml_data = raw.decode('utf-8', errors='ignore').strip()
                        logger.info(f"[ANPR] XML получен из request.body, длина={len(xml_data)}")
                    else:
                        logger.error("[ANPR] Тело запроса пустое и anpr.xml отсутствует")
                        raise ParseError('No XML data found in request')
                except Exception as e:
                    logger.error(f"[ANPR] Ошибка чтения тела запроса: {e}")
                    raise ParseError('Unable to read request body')

            if not xml_data:
                logger.error("[ANPR] xml_data пустой после чтения")
                raise ParseError('Empty XML data')

            # Находим начало XML (на случай мусора перед <?xml...)
            xml_start = xml_data.find('<')
            if xml_start > 0:
                xml_data = xml_data[xml_start:]

            root = ET.fromstring(xml_data)

            # Извлекаем пространство имён
            ns_uri = root.tag.split('}')[0].strip('{') if '}' in root.tag else ''
            ns = {'ns': ns_uri} if ns_uri else {}
            prefix = 'ns:' if ns_uri else ''

            def find_text(element, tag):
                node = element.find(f'.//{prefix}{tag}', ns)
                return node.text if node is not None else None

            anpr_data.update({
                'ip_address': find_text(root, 'ipAddress'),
                'date_time': find_text(root, 'dateTime'),
                'event_type': find_text(root, 'eventType'),
                'mac_address': find_text(root, 'macAddress'),
                'device_uuid': find_text(root, 'UUID') or find_text(root, 'deviceUUID'),
            })
            anpr_data['serial'] = self.extract_serial_from_uuid(anpr_data['device_uuid'])

            # Извлекаем ANPR-данные
            anpr_element = root.find(f'.//{prefix}ANPR', ns)
            if anpr_element is not None:
                anpr_data.update({
                    'license_plate': find_text(anpr_element, 'licensePlate'),
                    'confidence_level': find_text(anpr_element, 'confidenceLevel'),
                    'vehicle_type': find_text(anpr_element, 'vehicleType'),
                    'direction': find_text(anpr_element, 'direction'),
                    'vehicle_color': find_text(anpr_element, 'color'),
                    'vehicle_list': find_text(anpr_element, 'vehicleListName'),
                })
            else:
                logger.warning("[ANPR] Элемент <ANPR> не найден в XML")

            plate = (anpr_data.get('license_plate') or '').upper().strip()
            UNREADABLE = {'UNKNOWN', 'N/A', '-', ''}
            if plate in UNREADABLE or len(plate) < 3:
                mac_raw = (anpr_data.get('mac_address') or '').lower().replace('-', ':').replace('.', ':')
                UNKNOWN_SAVE_MAC = '84:94:59:76:a6:d2'
                if mac_raw == UNKNOWN_SAVE_MAC:
                    for field_name, file_obj in request.FILES.items():
                        if field_name == 'anpr.xml':
                            continue
                        if file_obj.content_type.startswith('image/'):
                            saved_path = save_image(file_obj, file_obj.name, subfolder='unknown')
                            logger.info(f"[ANPR] Нераспознанный номер с {UNKNOWN_SAVE_MAC} — сохранено: {field_name} -> {saved_path}")
                logger.info(
                    f"[ANPR] Номер не распознан ('{plate}') — "
                    f"mac={anpr_data.get('mac_address')}, пропущено без сохранения"
                )
                return Response({'status': 'skip', 'message': 'Номер не распознан'}, status=status.HTTP_200_OK)

            logger.info(
                f"[ANPR] Распознано: mac={anpr_data.get('mac_address')}, "
                f"plate={plate}, "
                f"event={anpr_data.get('event_type')}, "
                f"direction={anpr_data.get('direction')}"
            )

            # Сохраняем изображения; field_name = 'vehiclePicture.jpg' / 'licensePlatePicture.jpg'
            for field_name, file_obj in request.FILES.items():
                if field_name == 'anpr.xml':
                    continue
                if file_obj.content_type.startswith('image/'):
                    saved_path = save_image(file_obj, file_obj.name)
                    saved_images.append({
                        'original_name': field_name,
                        'saved_path': saved_path,
                        'content_type': file_obj.content_type,
                        'size': file_obj.size,
                    })
                    logger.info(f"[ANPR] Изображение сохранено: {field_name} -> {saved_path}")

            anpr_data['saved_images'] = saved_images

            parking_result = self.process_parking_session(anpr_data)
            logger.info(f"[ANPR] Результат сессии: {parking_result}")

            return Response({
                'status': 'success',
                'data': anpr_data,
                'parking_session': parking_result
            }, status=status.HTTP_200_OK)

        except ET.ParseError as e:
            logger.error(f"[ANPR] Ошибка парсинга XML: {e}")
            return Response({
                'status': 'error',
                'message': 'Invalid XML format',
                'detail': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"[ANPR] Ошибка обработки запроса: {e}", exc_info=True)
            return Response({
                'status': 'error',
                'message': 'Failed to process request',
                'detail': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def process_parking_session(self, anpr_data):
        """
        Обрабатывает данные от камеры и создает/обновляет сессию парковки
        """
        try:
            mac_address = anpr_data.get('mac_address')
            license_plate = anpr_data.get('license_plate')
            confidence_level = float(anpr_data.get('confidence_level', 0)) if anpr_data.get('confidence_level') else None
            event_time_str = anpr_data.get('date_time')

            if not mac_address:
                logger.error("[ANPR] Отсутствует MAC-адрес в данных")
                return {'status': 'error', 'message': 'Отсутствует MAC-адрес устройства'}
            if not license_plate:
                logger.error(f"[ANPR] Отсутствует номер автомобиля (mac={mac_address})")
                return {'status': 'error', 'message': 'Отсутствует номер автомобиля'}

            license_plate = license_plate.upper().strip()

            # Определяем время события
            event_time = datetime.now()
            if event_time_str:
                try:
                    from zoneinfo import ZoneInfo
                    parsed_time = datetime.fromisoformat(event_time_str.replace('Z', '+00:00'))
                    if parsed_time.tzinfo is not None:
                        # Конвертируем в местное время (Asia/Samarkand, UTC+5), убираем tzinfo
                        event_time = parsed_time.astimezone(ZoneInfo(settings.TIME_ZONE)).replace(tzinfo=None)
                    else:
                        event_time = parsed_time
                except Exception as te:
                    logger.warning(f"[ANPR] Не удалось разобрать время '{event_time_str}': {te}, используем текущее")

            # Нормализуем MAC: приводим к нижнему регистру с двоеточиями
            mac_normalized = mac_address.lower().replace('-', ':').replace('.', ':')

            logger.info(f"[ANPR] Поиск устройства по MAC: {mac_normalized}")

            try:
                device = Devices.objects.get(macadress__iexact=mac_normalized)
            except Devices.DoesNotExist:
                # Попробуем без разделителей
                mac_clean = mac_normalized.replace(':', '')
                try:
                    device = Devices.objects.get(macadress__icontains=mac_clean)
                except Devices.DoesNotExist:
                    all_macs = list(Devices.objects.values_list('macadress', flat=True))
                    logger.error(
                        f"[ANPR] Устройство с MAC '{mac_normalized}' не найдено. "
                        f"Все MAC в БД: {all_macs}"
                    )
                    return {'status': 'error', 'message': f'Устройство с MAC {mac_normalized} не найдено'}
            except Devices.MultipleObjectsReturned:
                device = Devices.objects.filter(macadress__iexact=mac_normalized).first()
                logger.warning(f"[ANPR] Найдено несколько устройств с MAC {mac_normalized}, берём первое")

            logger.info(f"[ANPR] Устройство найдено: id={device.id}, направление={device.device_direction}, парковка={device.parking}")

            parking = device.parking
            device_direction = device.device_direction

            # Выбираем vehiclePicture как основное изображение
            saved_images = anpr_data.get('saved_images', [])
            image_path = next(
                (img['saved_path'] for img in saved_images if 'vehiclePicture' in img['original_name']),
                saved_images[0]['saved_path'] if saved_images else None
            )

            if device_direction == 'ENTRY':
                return self.handle_entry(parking, license_plate, event_time, mac_normalized, image_path, confidence_level)
            elif device_direction == 'EXIT':
                return self.handle_exit(parking, license_plate, event_time, mac_normalized, image_path, confidence_level)
            elif device_direction == 'UNIVERSAL':
                active_session = ParkingSession.objects.filter(
                    nomer=license_plate, parking=parking, status='ACTIVE'
                ).first()
                if active_session:
                    return self.handle_exit(parking, license_plate, event_time, mac_normalized, image_path, confidence_level)
                else:
                    return self.handle_entry(parking, license_plate, event_time, mac_normalized, image_path, confidence_level)
            else:
                logger.error(f"[ANPR] Неопределённое направление устройства: {device_direction}")
                return {'status': 'error', 'message': f'Неопределённое направление устройства: {device_direction}'}

        except Exception as e:
            logger.error(f"[ANPR] Ошибка обработки сессии: {e}", exc_info=True)
            return {'status': 'error', 'message': 'Ошибка при обработке сессии парковки', 'detail': str(e)}

    def handle_entry(self, parking, license_plate, event_time, device_mac, image_path, confidence_level):
        """Обработка въезда автомобиля"""
        try:
            existing_session = ParkingSession.objects.filter(
                nomer=license_plate,
                parking=parking,
                status='ACTIVE'
            ).first()

            if existing_session:
                logger.warning(f"Vehicle {license_plate} already has active session at {parking.nomi}")
                return {
                    'status': 'warning',
                    'message': f'Автомобиль {license_plate} уже находится на парковке',
                    'session_id': existing_session.id,
                    'entry_time': existing_session.entry_time.isoformat(),
                }

            today = event_time.date()
            is_repeat = ParkingSession.objects.filter(
                parking=parking,
                nomer__iexact=license_plate,
                status='EXITED',
                exit_time__date=today,
            ).exists()
            notes = 'Повторный въезд' if is_repeat else None

            parking_session = ParkingSession.objects.create(
                parking=parking,
                nomer=license_plate,
                entry_time=event_time,
                entry_device_serial=device_mac,
                entry_image_path=image_path,
                entry_confidence=confidence_level,
                status='ACTIVE',
                is_repeat=is_repeat,
                notes=notes,
            )

            is_bl = Blacklist.objects.filter(nomer__iexact=license_plate).exists()
            logger.info(f'Vehicle entry: {license_plate} at {parking.nomi} via {device_mac}, blacklisted={is_bl}, repeat={is_repeat}')
            return {
                'status': 'success',
                'action': 'entry',
                'message': f'Въезд автомобиля {license_plate} зарегистрирован',
                'session_id': parking_session.id,
                'entry_time': parking_session.entry_time.isoformat(),
                'parking': parking.nomi,
                'device_mac': device_mac,
                'is_blacklisted': is_bl,
                'is_repeat': is_repeat,
            }
        except Exception as e:
            logger.error(f"Entry handling error: {str(e)}")
            return {'status': 'error', 'message': 'Ошибка при регистрации въезда', 'detail': str(e)}

    def handle_exit(self, parking, license_plate, event_time, device_mac, image_path, confidence_level):
        """Обработка выезда автомобиля"""
        try:
            active_session = ParkingSession.objects.filter(
                nomer=license_plate,
                parking=parking,
                status='ACTIVE'
            ).first()

            today = event_time.date()
            exited_today = ParkingSession.objects.filter(
                parking=parking,
                nomer__iexact=license_plate,
                status='EXITED',
                exit_time__date=today,
            ).exists()
            is_repeat = exited_today
            notes = 'Повторный въезд' if is_repeat else None

            if not active_session:
                logger.warning(f"No active session for {license_plate} at {parking.nomi}, creating exit-only session")
                active_session = ParkingSession(
                    parking=parking,
                    nomer=license_plate,
                    entry_time=None,
                    exit_time=event_time,
                    exit_device_serial=device_mac,
                    exit_image_path=image_path,
                    exit_confidence=confidence_level,
                    status='EXITED',
                    payment_status='PENDING',
                    is_repeat=is_repeat,
                    notes=notes,
                )
                active_session.save()
                total_amount = active_session.calculated_amount or 0
            else:
                if is_repeat and not active_session.is_repeat:
                    active_session.is_repeat = True
                    active_session.notes = notes
                active_session.exit_time = event_time
                active_session.exit_device_serial = device_mac
                active_session.exit_image_path = image_path
                active_session.exit_confidence = confidence_level
                active_session.status = 'EXITED'
                active_session.payment_status = 'PENDING'
                active_session.save()
                total_amount = active_session.calculated_amount or 0

            settings_obj = getattr(parking, 'settings', None)
            manual_close = settings_obj.exit_manual_close if settings_obj else False
            if not manual_close:
                from parking.tasks import auto_confirm_exit_payment
                window_seconds = settings_obj.exit_window_seconds if settings_obj else 10
                try:
                    auto_confirm_exit_payment.apply_async(
                        args=[active_session.id], countdown=window_seconds or 10
                    )
                except Exception as e:
                    logger.warning(
                        f'Failed to schedule auto_confirm_exit_payment for session {active_session.id}: {e}'
                    )

            is_bl = Blacklist.objects.filter(nomer__iexact=license_plate).exists()
            try:
                is_vip_exit = active_session.is_vip()
            except Exception:
                is_vip_exit = False
            logger.info(f'Vehicle exit: {license_plate} from {parking.nomi} via {device_mac}. Amount: {total_amount}')

            # Push exit event via WebSocket
            try:
                from asgiref.sync import async_to_sync
                from channels.layers import get_channel_layer
                payload = {
                    'event': 'exit',
                    'id': active_session.id,
                    'nomer': active_session.nomer,
                    'entry_time': active_session.entry_time.isoformat() if active_session.entry_time else None,
                    'exit_time': active_session.exit_time.isoformat(),
                    'calculated_amount': float(total_amount),
                    'current_amount': float(total_amount),
                    'payment_status': active_session.payment_status,
                    'is_blacklisted': is_bl,
                    'is_vip': is_vip_exit,
                    'entry_image_path': active_session.entry_image_path,
                    'exit_image_path': active_session.exit_image_path,
                }
                channel_layer = get_channel_layer()
                async_to_sync(channel_layer.group_send)(
                    f'exits_{parking.id}',
                    {'type': 'exit_event', 'data': payload}
                )
            except Exception as ws_err:
                logger.warning(f'WebSocket push failed: {ws_err}')

            return {
                'status': 'success',
                'action': 'exit',
                'message': f'Выезд автомобиля {license_plate} зарегистрирован',
                'session_id': active_session.id,
                'entry_time': active_session.entry_time.isoformat() if active_session.entry_time else None,
                'exit_time': active_session.exit_time.isoformat(),
                'calculated_amount': float(total_amount),
                'parking': parking.nomi,
                'device_mac': device_mac,
                'is_blacklisted': is_bl,
            }
        except Exception as e:
            logger.error(f"Exit handling error: {str(e)}")
            return {'status': 'error', 'message': 'Ошибка при регистрации выезда', 'detail': str(e)}

@login_required
def devices_list(request, maydon_id=None):
    """Get all devices with their associated jarima maydon information."""
    if maydon_id:
        devices = Devices.objects.filter(parking=maydon_id)
    else:
        devices = Devices.objects.all()
    
    context = {
        'devices': devices,
        'maydon_id': maydon_id
    }
    return render(request, 'devices_list.html', context)

@login_required
def device_list_page(request, maydon_id):
    """View for displaying devices of a specific impound lot."""
    maydon = get_object_or_404(Parking, pk=maydon_id)
    devices = Devices.objects.filter(parking=maydon)
    context = {
        'maydon': maydon,
        'devices': devices
    }
    return render(request, 'device_list_page.html', context)

@login_required
def root_view(request):
    """Root view that redirects users based on their role."""
    user = request.user
    if user.is_superuser or user.is_staff:
        return HttpResponseRedirect('/dashboard/')
    try:
        profile = user.profile
        if profile.role == UserProfile.ADMIN:
            return HttpResponseRedirect('/dashboard/')
        elif profile.role in (UserProfile.VILOYAT, UserProfile.SHAHAR):
            return HttpResponseRedirect('/regional-dashboard/')
        elif profile.role == UserProfile.PARKING_ROLE:
            if is_owner(user):
                return HttpResponseRedirect('/owner-dashboard/')
    except Exception:
        pass
    if is_owner(user):
        return HttpResponseRedirect('/owner-dashboard/')
    return HttpResponseRedirect('/login/')

@login_required
def dashboard_view(request):
    """Render the dashboard page."""
    # Проверяем права пользователя
    if is_owner(request.user):
        # Если пользователь владелец штрафплощадки, перенаправляем на его дашбоард
        return HttpResponseRedirect('/owner-dashboard/')
    elif request.user.is_staff or request.user.is_superuser:
        # Если пользователь админ, показываем админский дашбоард
        return render(request, 'dashboard.html')
    else:
        # Если обычный пользователь, перенаправляем на страницу входа
        return HttpResponseRedirect('/login/')

@login_required
def tarif_list_page(request, maydon_id):
    maydon = get_object_or_404(Parking, pk=maydon_id)
    return render(request, 'dashboard/tarif_list.html', {'maydon': maydon})

@api_view(['POST', 'GET'])
@permission_classes([AllowAny])  # Allow any user to logout
@csrf_exempt
def logout_api(request):
    """Handle logout API requests."""
    try:
        # Log the request for debugging
        print(f"Logout request from user: {request.user}")
        print(f"Request method: {request.method}")
        print(f"User authenticated: {request.user.is_authenticated}")
        
        # Check if user is authenticated before logout
        if request.user.is_authenticated:
            username = request.user.username
            logout(request)
            return JsonResponse({
                'message': f'Logout successful for user {username}',
                'status': 'success',
                'user': username
            })
        else:
            # User is already logged out
            return JsonResponse({
                'message': 'User already logged out',
                'status': 'success',
                'user': None
            })
    except Exception as e:
        print(f"Logout error: {str(e)}")
        return JsonResponse({
            'message': f'Logout error: {str(e)}',
            'status': 'error'
        }, status=500)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_current_user(request):
    """Get current user data."""
    user = request.user
    return JsonResponse({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name
    })

@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
@csrf_exempt
def devices_api(request):
    if request.method == 'GET':
        devices = Devices.objects.all()
        serializer = DevicesSerializer(devices, many=True)
        return Response(serializer.data)
    if request.method == 'POST':
        serializer = DevicesSerializer(data=request.data)
        if serializer.is_valid():
            validated_data = serializer.validated_data
            device_type = validated_data.get('device_type')
            macadress = validated_data.get('macadress')
            serial = validated_data.get('serial')
            kod = validated_data.get('kod')
            parking = validated_data.get('parking')
            primech = validated_data.get('primech')

            serial_is_added = Devices.objects.filter(Q(serial=serial)).all()
            if serial_is_added.count() > 0:            
                text = serial + " serial bazada mavjud! "                
                context = {'error': text}
                return Response(context, status=status.HTTP_400_BAD_REQUEST)
            else:
                try:
                    token, areaDomain = get_token()
                    if token:
                        devices = device_list(token, areaDomain)
                        print('devices=')
                        print(devices)
                        if serial in devices:
                            device_added = 'True'
                        if device_added != 'True':
                            # if add_device:
                            device_added = add_device(request, token, areaDomain, serial, kod,
                                                         "8a69861495f68da70195fbc0009f1fbe")
                        if device_added == 'True':
                            print('device http post')
                            post_httppost(request, token, areaDomain, serial)
                        
                except Exception as error:
                    text = "Add device error:"
                    context = {'text': text, 'message': error}
                    print(error)               
                
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([AllowAny])
def device_detail_api(request, pk):
    try:
        device = Devices.objects.get(pk=pk)
    except Devices.DoesNotExist:
        return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = DevicesSerializer(device)
        return Response(serializer.data)

    if request.method == 'PUT':
        serializer = DevicesSerializer(device, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'DELETE':
        device.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
@csrf_exempt
def tarif_list_create(request):
    """
    GET: ?parking=<id> - список тарифов для штрафплощадки
    POST: создать тариф
    """
    parking_id = request.GET.get('parking')
    if request.method == 'GET':
        if parking_id and parking_id != 'undefined':
            try:
                # Validate that parking_id is a valid integer
                parking_id = int(parking_id)
                tarifs = Tarif.objects.filter(parking_id=parking_id)
            except (ValueError, TypeError):
                # If parking_id is not a valid integer, return empty list
                tarifs = Tarif.objects.none()
        else:
            tarifs = Tarif.objects.all()
        serializer = TarifSerializer(tarifs, many=True)
        return Response(serializer.data)
    if request.method == 'POST':
        serializer = TarifSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['PUT', 'DELETE'])
@permission_classes([AllowAny])
def tarif_update_delete(request, pk):
    try:
        tarif = Tarif.objects.get(pk=pk)
    except Tarif.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    if request.method == 'PUT':
        serializer = TarifSerializer(tarif, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    if request.method == 'DELETE':
        tarif.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


def get_token():
    url = "https://api.hik-partner.com/api/hpcgw/v1/token/get"

    msg = {
        "appKey": "gral72zhbbd8e4i4kh75hqgvxb8y7cra",
        "secretKey": "73j3uc0axw89x5xhcq7pmc68fsddyxr9"
    }
    headers = {'Content-Type': 'application/json'}
    expire_query = Hikvision.objects.all()
    if expire_query.count() == 0:
        try:
            response = requests.post(url, data=json.dumps(msg), headers=headers, verify=False, timeout=15).json()
            token = response["data"]["accessToken"]
            expireTime = response["data"]["expireTime"]
            areaDomain = response["data"]["areaDomain"]
            # Hikvision.objects.create(token=token, areaDomain=areaDomain, expireTime=datetime.fromtimestamp(expireTime/1000))
            Hikvision.objects.create(token=token, areaDomain=areaDomain, expireTime='2024-04-28T02:30:00')
            return token, areaDomain
        except Exception as error:
            print(error)
            return
    else:
        expire_query = Hikvision.objects.get()
        expireTime = expire_query.expireTime
        diff = datetime.now(timezone.utc) - expireTime
        if diff.total_seconds() > 1:
            response = requests.post(url, data=json.dumps(msg), headers=headers, verify=False, timeout=15).json()
            token = response["data"]["accessToken"]
            expireTime = response["data"]["expireTime"]
            areaDomain = response["data"]["areaDomain"]
            Hikvision.objects.update(token=token, areaDomain=areaDomain,
                                     expireTime=datetime.fromtimestamp(expireTime / 1000))
        expire_query = Hikvision.objects.get()
        token = expire_query.token
        areaDomain = expire_query.areaDomain
        return token, areaDomain
    

def device_list(token, areaDomain):
    url = areaDomain + "/api/hpcgw/v1/device/list"
    page = 1
    totalpage = 0
    serials = []
    headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + token}
    msg = {
        "page": page,
        "pageSize": 200,
        "siteId": "8a69861495f68da70195fbc0009f1fbe"
    }
    try:
        response = requests.post(url, data=json.dumps(msg), headers=headers, verify=False, timeout=15).json()
        # print("device list response: ")
        # print(response)
        errorcode = response["errorCode"]
        if errorcode == "0":
            data = response["data"]
            totalpage = data["totalPage"]
            if totalpage > page:
                while page <= totalpage:
                    rows = data['rows']
                    for row in rows:
                        serials.append(row['deviceSerial'])
                    page = page + 1
                    msg = {
                        "page": page,
                        "pageSize": 200,
                        "siteId": "8a69861495f68da70195fbc0009f1fbe"
                    }
                    response = requests.post(url, data=json.dumps(msg), headers=headers, verify=False, timeout=15).json()
                    data = response["data"]
                    totalpage = data["totalPage"]
            else:
                rows = data['rows']
                for row in rows:
                    serials.append(row['deviceSerial'])
            return serials
        else:
            print(response["errorCode"] + " xatolik yuz berdi!")
    except Exception as error:
        print("device list xatolik yuz berdi: ")
        print(error)


def add_device(request, token, areaDomain, serial, code, siteid):
    url = areaDomain + "/api/hpcgw/v2/device/add"
    headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + token}
    msg = {
        "deviceList": [
            {
                "deviceSerial": serial,
                "validateCode": code,
                "extendInfo": "xxx"
            }
        ],
        "siteId": siteid
    }
    response = requests.post(url, data=json.dumps(msg), headers=headers, verify=False, timeout=15).json()
    print(response)
    errorcode = response["errorCode"]
    if errorcode != "0":
        text = serial + " raqamli apparat bilan xatolik ro`y berdi!!!. "
        parsedMessages = response
        try:
            jsonList = parsedMessages['data']['addFailedList']
            for students in jsonList:
                status_code = students['failReason']
                print(status_code)
                if status_code == 'EVZ20007':
                    text = serial + " raqamli apparat o`chiq. Oldin apparatni yoqing!!!:"
                elif status_code == 'EVZ20002' or status_code == 'EVZ20014':
                    text = serial + " raqamli apparat mavjud emas. Seriya raqamni tekshiring!!!:"
                elif status_code == 'EVZ20010' or status_code == 'EVZ60042':
                    text = serial + " raqamli apparat paroli noto`g`ri. Parolni tekshiring!!!:"
                elif status_code == 'EVZ20017' or status_code == 'EVZ20020' or status_code == 'EVZ20029':
                    text = serial + " raqamli apparat oldin qo`shilgan. Administratorga murojaat qiling!!!:"
                elif status_code == 'EVZ60050':
                    text = serial + " raqamli apparat eskirgan. Proshivkani yangilang!!!:"
                elif status_code == 'EVZ20008':
                    text = serial + " raqamli apparatdan ma'lumot yetib kelmadi. Apparatga ulangan internet tezligini tekshiring!!!:"
                elif status_code == 'EVZ60051':
                    text = serial + " raqamli apparat tizimga mos emas. Boshqa apparat o`rnating!!!:"
                elif status_code == 'EVZ60043':
                    text = "Bu sayt to`lgan! Boshqa apparat qo`shib bo`lmaydi. Administratorga murojaat qiling!!!:"
                elif status_code == 'EVZ20013':
                    text = serial + (
                        " raqamli apparat boshqa foydalanuvchi tominidan Hikvision saytiga ro`yxatdan o`tgan. "
                        "Boshqa apparat o`rnating yoki Administratorga murojaat qiling!!!:")
        except:
            text = serial + " raqamli apparat bilan xatolik ro`y berdi!!! Xatolik kodlari:" + str(
                errorcode)
        return text
    else:
        Device_status.objects.create(deviceSerial=serial, status="online")
        return 'True'
        # context = {'text': text, 'message': error}
        # return render(request, 'natija.html', context)


def post_httppost(request, token, areaDomain, serial):
    url = areaDomain + "/api/hpcgw/v1/device/transparent/ISAPI/Event/notification/httpHosts"
    headers = {
        'Content-Type': 'application/xml',
        'Authorization': 'Bearer ' + token,
        'x-devserial': serial,
    }

    xml_data = f"""<HttpHostNotificationList version="2.0" xmlns="http://www.isapi.org/ver20/XMLSchema">
        <HttpHostNotification>
            <id>1</id>
            <url>/api/v1/httppost/</url>
            <protocolType>HTTP</protocolType>
            <parameterFormatType>JSON</parameterFormatType>
            <addressingFormatType>hostname</addressingFormatType>
            <hostName>bionetavto.uz</hostName>
            <portNo>80</portNo>
            <httpAuthenticationMethod>none</httpAuthenticationMethod>
            <SubscribeEvent>
                <heartbeat>30</heartbeat>
                <eventMode>all</eventMode>
                <EventList>
                    <Event>
                        <type>AccessControllerEvent</type>
                        <minorAlarm></minorAlarm>
                        <minorException></minorException>
                        <minorOperation></minorOperation>
                        <minorEvent></minorEvent>
                        <pictureURLType>URL</pictureURLType>
                    </Event>
                </EventList>
            </SubscribeEvent>
        </HttpHostNotification>
    </HttpHostNotificationList>"""

    try:
        response = requests.put(url, data=xml_data, headers=headers, verify=False, timeout=15)
        # Попробуем разобрать JSON
        response_json = response.json()  # Если сервер вернул JSON-ошибку, это сработает
        print("Ошибка от сервера:", response_json)

        # Можно извлечь сообщение об ошибке
        error_message = response_json.get("error", "Неизвестная ошибка")
        print(f"Сообщение об ошибке: {error_message}")        

    except json.JSONDecodeError:
        # Если JSON не разобрался — значит, это XML, обрабатываем его
        print("Ответ сервера в формате XML, продолжаем обработку...")
        xml_response = response.text  # Получаем XML-ответ
        print(xml_response)
        root = ET.fromstring(xml_response)
        print(root)

        ns = {'ns': 'urn:psialliance-org'}  # Пространство имён из XML
        status_element = root.find(".//ns:statusCode", ns)
        status = status_element.text if status_element is not None else "Не найдено"

        print(f"Статус ответа: {status}")

        if int(status) == 1:
            print("HttpHost записан")              


def is_owner(user):
    return user.groups.filter(name='owner').exists()


def get_parkings_for_user(user):
    """Returns queryset of Parking objects accessible by this user based on UserProfile.role."""
    if user.is_superuser:
        return Parking.objects.filter(isactive=True)
    try:
        profile = user.profile
        if profile.role == UserProfile.ADMIN:
            return Parking.objects.filter(isactive=True)
        elif profile.role == UserProfile.VILOYAT and profile.viloyat:
            return Parking.objects.filter(viloyat=profile.viloyat, isactive=True)
        elif profile.role == UserProfile.SHAHAR and profile.tumanshahar:
            return Parking.objects.filter(tumanshahar=profile.tumanshahar, isactive=True)
    except Exception:
        pass
    p = get_parking_for_user(user)
    return Parking.objects.filter(pk=p.pk) if p else Parking.objects.none()


def is_regional_user(user):
    """True for admin/viloyat/shahar roles."""
    if user.is_superuser or user.is_staff:
        return True
    try:
        return user.profile.role in (UserProfile.ADMIN, UserProfile.VILOYAT, UserProfile.SHAHAR)
    except Exception:
        return False


def auto_close_old_sessions(parking):
    """Deletes ACTIVE sessions older than ParkingSettings.auto_close_days days."""
    try:
        ps = ParkingSettings.objects.get(parking=parking)
        if not ps.auto_close_days or ps.auto_close_days <= 0:
            return
        cutoff = datetime.now() - timedelta(days=ps.auto_close_days)
        deleted, _ = ParkingSession.objects.filter(
            parking=parking, status='ACTIVE', entry_time__lt=cutoff
        ).delete()
        if deleted:
            logger.info(f'[AutoClose] Deleted {deleted} old sessions for {parking.nomi}')
    except ParkingSettings.DoesNotExist:
        pass
    except Exception as e:
        logger.error(f'[AutoClose] Error: {e}')


def get_parking_for_user(user):
    """
    Возвращает парковку для пользователя.
    Сначала ищет через Polzovatel (основной путь),
    затем через Parking.user (для суперпользователей/устаревших записей).
    """
    try:
        polzovatel = Polzovatel.objects.get(user=user)
        if polzovatel.parking:
            return polzovatel.parking
    except Polzovatel.DoesNotExist:
        pass
    return Parking.objects.filter(user=user).first()


def session_serializer_context(parking, request=None):
    """Контекст для ParkingSessionSerializer: VIP-номера с примечаниями, абонементы и т.д."""
    from datetime import date as _date
    from django.core.cache import cache

    today_date = _date.today()
    pid = parking.id

    vip_map = cache.get(f'vip_map_{pid}')
    if vip_map is None:
        vip_map = {
            n.upper(): (p or '')
            for n, p in VIPNomer.objects.filter(parking_id=pid).values_list('nomer', 'primech')
        }
        cache.set(f'vip_map_{pid}', vip_map, 60)

    abonement_map = cache.get(f'abonement_map_{pid}')
    if abonement_map is None:
        abonement_map = {
            a.nomer.upper(): a
            for a in Abonement.objects.filter(parking_id=pid, end_date__gte=today_date)
        }
        cache.set(f'abonement_map_{pid}', abonement_map, 60)

    blacklist_set = cache.get('blacklist_set_global')
    if blacklist_set is None:
        blacklist_set = set(n.upper() for n in Blacklist.objects.values_list('nomer', flat=True))
        cache.set('blacklist_set_global', blacklist_set, 60)

    tarifs = cache.get(f'tarifs_{pid}')
    if tarifs is None:
        tarifs = list(PaidParkingTarif.objects.filter(parking_id=pid).order_by('from_minutes'))
        cache.set(f'tarifs_{pid}', tarifs, 60)

    ctx = {
        'vip_map': vip_map,
        'abonement_map': abonement_map,
        'blacklist_set': blacklist_set,
        'tarifs': tarifs,
        'today_date': today_date,
    }
    if request is not None:
        ctx['request'] = request
    return ctx


def broadcast_exit_payment_update(session):
    """Уведомить все открытые дашборды об изменении оплаты сессии."""
    try:
        from asgiref.sync import async_to_sync
        from channels.layers import get_channel_layer

        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f'exits_{session.parking_id}',
            {
                'type': 'exit_event',
                'data': {
                    'event': 'payment_update',
                    'id': session.id,
                    'payment_status': session.payment_status,
                    'calculated_amount': float(session.calculated_amount or 0),
                },
            },
        )
    except Exception as e:
        logger.warning(f'WebSocket payment_update failed: {e}')


@ensure_csrf_cookie
@login_required
def owner_dashboard_view(request):
    if not is_owner(request.user):
        return HttpResponseRedirect('/dashboard/')
    return render(request, 'dashboard/owner_dashboard.html', {'user': request.user})

# --- OWNER API ---

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_maydon(request):
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    parking = get_parking_for_user(request.user)
    if not parking:
        return Response({'detail': 'No parking found'}, status=404)
    data = {
        'id': parking.id,
        'nomi': parking.nomi,
        'adres': parking.adres,
        'telefon': parking.telefon,
        'direktor': parking.direktor,
        'isactive': parking.isactive,
        'primech': parking.primech,
    }
    return Response(data)

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def my_avtos(request):
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    
    maydon = get_parking_for_user(request.user)
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    
    if request.method == 'GET':
        avtos = Avto.objects.filter(parking=maydon)
        # exclude вышедшие авто
        exited_ids = AvtoChiqish.objects.values_list('avto_id', flat=True)
        avtos = avtos.exclude(id__in=exited_ids)
        
        result = []
        for avto in avtos:
            days = (timezone.now().date() - avto.sana.date()).days + 1
            avto_data = AvtoSerializer(avto).data
            
            # Используем выбранный тариф или первый доступный тариф по умолчанию
            if avto.tarif:
                tarif_value = float(avto.tarif.tarif) if avto.tarif.tarif else 0
            else:
                tarif = Tarif.objects.filter(parking=maydon).first()
                tarif_value = float(tarif.tarif) if tarif else 0
            
            avto_data.update({
                'tarif': tarif_value,
                'days': days,
                'summa': days * tarif_value,
            })
            result.append(avto_data)
        return Response(result)
    
    if request.method == 'POST':
        data = request.data.copy()
        data['parking'] = maydon.id
        serializer = AvtoSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)

@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def my_avtos_detail(request, pk):
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    maydon = get_parking_for_user(request.user)
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    try:
        avto = Avto.objects.get(pk=pk, parking=maydon)
    except Avto.DoesNotExist:
        return Response({'detail': 'Not found'}, status=404)
    if request.method == 'PUT':
        data = request.data.copy()
        data['parking'] = maydon.id
        serializer = AvtoSerializer(avto, data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)
    if request.method == 'DELETE':
        avto.delete()
        return Response(status=204)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_exited_avtos(request):
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    maydon = get_parking_for_user(request.user)
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    # Получаем даты из параметров или используем текущую дату по умолчанию
    start_param = request.GET.get('start')
    end_param = request.GET.get('end')
    
    if start_param:
        start = parse_date(start_param)
    else:
        start = datetime.now().date()
        
    if end_param:
        end = parse_date(end_param)
    else:
        end = datetime.now().date()
    
    chiqish_qs = AvtoChiqish.objects.filter(avto__parking=maydon)
    chiqish_qs = chiqish_qs.filter(chiqish__date__gte=start)
    chiqish_qs = chiqish_qs.filter(chiqish__date__lte=end)
    result = []
    for chiqish in chiqish_qs.select_related('avto'):
        avto = chiqish.avto
        tarif = Tarif.objects.filter(parking=maydon).first()
        tarif_value = float(tarif.tarif) if tarif else 0
        days = (chiqish.chiqish.date() - avto.sana.date()).days + 1
        total_summa = days * tarif_value
        
        # Получаем сумму всех оплат
        total_oplata = Oplata.objects.filter(avto=avto).aggregate(
            total=models.Sum('summa')
        )['total'] or 0
        
        # Получаем информацию о разрешении
        ruxsat = Ruxsat.objects.filter(avto=avto).first()
        
        result.append({
            'id': avto.id,
            'nomer': avto.nomer,
            'tip': avto.tip.id if avto.tip else None,
            'tip_nomi': avto.tip.tip if avto.tip else '',
            'modelavto': avto.modelavto.id if avto.modelavto else None,
            'modelavto_nomi': avto.modelavto.modelavto if avto.modelavto else '',
            'markaavto': avto.markaavto,
            'xolati': avto.xolati,
            'yoqilgi': avto.yoqilgi,
            'xaydovchi_fio': avto.xaydovchi_fio,
            'olib_keldi': avto.olib_keldi,
            'sabab': avto.sabab,
            'sana': avto.sana,
            'chiqish': chiqish.chiqish,
            'tarif': tarif_value,
            'days': days,
            'summa': total_summa,
            'total_summa': total_summa,
            'total_oplata': total_oplata,
            'ostatok': total_summa - total_oplata,
            'ruxsat_fio': ruxsat.ruxsat_fio if ruxsat else None,
            'primech': avto.primech,
        })
    return Response(result)

# --- ADMIN USER/GROUP API ---
from rest_framework.permissions import IsAdminUser

@api_view(['GET', 'POST'])
@permission_classes([IsAdminUser])
@csrf_exempt
def users_api(request):
    if request.method == 'GET':
        users = User.objects.all()
        result = []
        for user in users:
            result.append({
                'id': user.id,
                'username': user.username,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'email': user.email,
                'groups': [g.name for g in user.groups.all()]
            })
        return Response(result)
    if request.method == 'POST':
        data = request.data
        user = User.objects.create_user(
            username=data['username'],
            email=data.get('email', ''),
            password=data.get('password', None),
            first_name=data.get('first_name', ''),
            last_name=data.get('last_name', '')
        )
        if 'groups' in data:
            user.groups.set(Group.objects.filter(id__in=data['groups']))
        user.save()
        return Response({'id': user.id, 'username': user.username}, status=201)

@api_view(['PUT', 'DELETE'])
@permission_classes([IsAdminUser])
def user_detail_api(request, pk):
    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return Response({'detail': 'Not found'}, status=404)
    if request.method == 'PUT':
        data = request.data
        user.username = data.get('username', user.username)
        user.first_name = data.get('first_name', user.first_name)
        user.last_name = data.get('last_name', user.last_name)
        user.email = data.get('email', user.email)
        if data.get('password'):
            user.set_password(data['password'])
        if 'groups' in data:
            user.groups.set(Group.objects.filter(id__in=data['groups']))
        user.save()
        return Response({'id': user.id, 'username': user.username})
    if request.method == 'DELETE':
        user.delete()
        return Response(status=204)

@api_view(['GET'])
@permission_classes([IsAdminUser])
@csrf_exempt
def groups_api(request):
    groups = Group.objects.all()
    result = [{'id': g.id, 'name': g.name} for g in groups]
    print(result)
    return Response(result)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def pay_api(request):
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    maydon = get_parking_for_user(request.user)
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    avto_id = request.data.get('avto_id')
    summa = request.data.get('summa')
    primech = request.data.get('primech', '')
    if not avto_id or not summa:
        return Response({'detail': 'avto_id and summa required'}, status=400)
    try:
        avto = Avto.objects.get(pk=avto_id, parking=maydon)
    except Avto.DoesNotExist:
        return Response({'detail': 'Avto not found'}, status=404)
    oplata = Oplata.objects.create(parking=maydon, avto=avto, summa=summa, ostatok=0, primech=primech)
    return Response({'id': oplata.id, 'summa': oplata.summa, 'primech': oplata.primech}, status=201)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def oplata_history_api(request):
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    maydon = get_parking_for_user(request.user)
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    avto_id = request.GET.get('avto_id')
    if not avto_id:
        return Response({'detail': 'avto_id required'}, status=400)
    oplatas = Oplata.objects.filter(parking=maydon, avto_id=avto_id)
    start = request.GET.get('start')
    end = request.GET.get('end')
    if start:
        oplatas = oplatas.filter(sana__date__gte=parse_date(start))
    if end:
        oplatas = oplatas.filter(sana__date__lte=parse_date(end))
    oplatas = oplatas.order_by('-sana')
    serializer = OplataSerializer(oplatas, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def oplata_history_all_api(request):
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    maydon = get_parking_for_user(request.user)
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    oplatas = Oplata.objects.filter(parking=maydon)
    start = request.GET.get('start')
    end = request.GET.get('end')
    from django.utils.dateparse import parse_date
    if start:
        oplatas = oplatas.filter(sana__date__gte=parse_date(start))
    if end:
        oplatas = oplatas.filter(sana__date__lte=parse_date(end))
    oplatas = oplatas.select_related('avto').order_by('-sana')
    serializer = OplataSerializer(oplatas, many=True)
    return Response(serializer.data)


# API для Polzovatel
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
@csrf_exempt
def polzovatel_list_create(request):
    if request.method == 'GET':
        polzovatels = Polzovatel.objects.select_related('user', 'parking').all()
        serializer = PolzovatelSerializer(polzovatels, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        data = request.data
        
        # Создаем пользователя Django
        try:
            user = User.objects.create_user(
                username=data.get('username'),
                email=data.get('email'),
                password=data.get('password'),
                first_name=data.get('first_name', ''),
                last_name=data.get('last_name', '')
            )
            
            # Создаем запись Polzovatel
            polzovatel_data = {
                'user': user.id,
                'login': data.get('login'),
                'parking': data.get('parking'),
                'parol': data.get('parol'),
                'isactive': data.get('isactive', True)
            }
            
            serializer = PolzovatelSerializer(data=polzovatel_data)
            if serializer.is_valid():
                polzovatel = serializer.save()

                has_maydon = polzovatel.parking is not None
                manage_user_groups(user, has_maydon)

                # Create / update UserProfile
                role = data.get('role', UserProfile.PARKING_ROLE)
                UserProfile.objects.update_or_create(
                    user=user,
                    defaults={
                        'role': role,
                        'viloyat_id': data.get('viloyat_id') or data.get('role_viloyat_id') or None,
                        'tumanshahar_id': data.get('tumanshahar_id') or data.get('role_tumanshahar_id') or None,
                    }
                )

                return Response(PolzovatelSerializer(polzovatel).data, status=status.HTTP_201_CREATED)
            else:
                user.delete()
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def polzovatel_detail_api(request, pk):
    try:
        polzovatel = Polzovatel.objects.get(pk=pk)
    except Polzovatel.DoesNotExist:
        return Response({'detail': 'Not found'}, status=404)
    
    if request.method == 'GET':
        serializer = PolzovatelSerializer(polzovatel)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        data = request.data
        
        try:
            # Обновляем пользователя Django
            user = polzovatel.user
            user.username = data.get('username', user.username)
            user.email = data.get('email', user.email)
            user.first_name = data.get('first_name', user.first_name)
            user.last_name = data.get('last_name', user.last_name)
            
            # Обновляем пароль, если он указан
            if data.get('password'):
                user.set_password(data['password'])
            
            user.save()
            
            # Обновляем запись Polzovatel
            parking_value = data.get('parking') if 'parking' in data else polzovatel.parking_id
            polzovatel_data = {
                'user': user.id,
                'login': data.get('login'),
                'parking': parking_value,
                'parol': data.get('parol'),
                'isactive': data.get('isactive', polzovatel.isactive)
            }
            
            serializer = PolzovatelSerializer(polzovatel, data=polzovatel_data)
            if serializer.is_valid():
                updated_polzovatel = serializer.save()

                has_maydon = updated_polzovatel.parking is not None
                manage_user_groups(user, has_maydon)

                # Update UserProfile
                UserProfile.objects.update_or_create(
                    user=user,
                    defaults={
                        'role': data.get('role', UserProfile.PARKING_ROLE),
                        'viloyat_id': data.get('viloyat_id') or data.get('role_viloyat_id') or None,
                        'tumanshahar_id': data.get('tumanshahar_id') or data.get('role_tumanshahar_id') or None,
                    }
                )

                return Response(PolzovatelSerializer(updated_polzovatel).data)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        # Удаляем пользователя Django вместе с Polzovatel
        user = polzovatel.user
        polzovatel.delete()
        user.delete()
        return Response(status=204)


@login_required
def polzovatel_list_page(request):
    """Страница со списком пользователей"""
    return render(request, 'polzovatel_list_page.html')


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def exit_avto_api(request):
    """
    API для регистрации выезда автомобиля со штрафплощадки
    """
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    
    maydon = get_parking_for_user(request.user)
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    
    avto_id = request.data.get('avto_id')
    ruxsat_fio = request.data.get('ruxsat_fio', '')
    primech = request.data.get('primech', '')
    
    if not avto_id:
        return Response({'detail': 'avto_id required'}, status=400)
    
    try:
        avto = Avto.objects.get(pk=avto_id, parking=maydon)
    except Avto.DoesNotExist:
        return Response({'detail': 'Avto not found'}, status=404)
    
    # Проверяем, не вышел ли уже автомобиль
    if AvtoChiqish.objects.filter(avto=avto).exists():
        return Response({'detail': 'Avto already exited'}, status=400)
    
    # Получаем тариф
    tarif = Tarif.objects.filter(parking=maydon).first()
    tarif_value = float(tarif.tarif) if tarif else 0
    
    # Рассчитываем количество дней и общую сумму
    days = (timezone.now().date() - avto.sana.date()).days + 1
    total_summa = days * tarif_value
    
    # Получаем сумму всех оплат по этому автомобилю
    total_oplata = Oplata.objects.filter(avto=avto).aggregate(
        total=models.Sum('summa')
    )['total'] or 0
    
    # Рассчитываем остаток к оплате
    ostatok = total_summa - total_oplata
    
    # Проверяем, полностью ли оплачен автомобиль
    if ostatok > 0:
        return Response({
            'detail': 'Avto not fully paid',
            'total_summa': total_summa,
            'total_oplata': total_oplata,
            'ostatok': ostatok,
            'days': days,
            'tarif': tarif_value
        }, status=400)
    
    # Создаем запись о разрешении на выезд
    ruxsat = Ruxsat.objects.create(
        parking=maydon,
        avto=avto,
        ruxsat_fio=ruxsat_fio,
        primech=primech
    )
    
    # Создаем запись о выезде
    chiqish = AvtoChiqish.objects.create(
        avto=avto,
        primech=primech
    )
    
    return Response({
        'id': chiqish.id,
        'avto_id': avto.id,
        'nomer': avto.nomer,
        'chiqish': chiqish.chiqish,
        'total_summa': total_summa,
        'total_oplata': total_oplata,
        'ostatok': ostatok,
        'days': days,
        'ruxsat_fio': ruxsat_fio,
        'primech': primech
    }, status=201)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def avto_exit_status_api(request, avto_id):
    """
    API для получения статуса готовности автомобиля к выезду
    """
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    
    maydon = get_parking_for_user(request.user)
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    
    try:
        avto = Avto.objects.get(pk=avto_id, parking=maydon)
    except Avto.DoesNotExist:
        return Response({'detail': 'Avto not found'}, status=404)
    
    # Проверяем, не вышел ли уже автомобиль
    if AvtoChiqish.objects.filter(avto=avto).exists():
        return Response({'detail': 'Avto already exited'}, status=400)
    
    # Получаем тариф
    tarif = Tarif.objects.filter(parking=maydon).first()
    tarif_value = float(tarif.tarif) if tarif else 0
    
    # Рассчитываем количество дней и общую сумму
    days = (timezone.now().date() - avto.sana.date()).days + 1
    total_summa = days * tarif_value
    
    # Получаем сумму всех оплат по этому автомобилю
    total_oplata = Oplata.objects.filter(avto=avto).aggregate(
        total=models.Sum('summa')
    )['total'] or 0
    
    # Рассчитываем остаток к оплате
    ostatok = total_summa - total_oplata
    
    # Получаем историю оплат
    oplatas = Oplata.objects.filter(avto=avto).order_by('-sana')
    oplata_history = []
    for oplata in oplatas:
        oplata_history.append({
            'id': oplata.id,
            'sana': oplata.sana,
            'summa': oplata.summa,
            'primech': oplata.primech
        })
    
    return Response({
        'avto_id': avto.id,
        'nomer': avto.nomer,
        'tip_nomi': avto.tip.tip if avto.tip else '',
        'modelavto_nomi': avto.modelavto.modelavto if avto.modelavto else '',
        'sana': avto.sana,
        'days': days,
        'tarif': tarif_value,
        'total_summa': total_summa,
        'total_oplata': total_oplata,
        'ostatok': ostatok,
        'can_exit': ostatok <= 0,
        'oplata_history': oplata_history
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def ruxsat_history_api(request):
    """
    API для получения истории разрешений на выезд
    """
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    
    maydon = get_parking_for_user(request.user)
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    
    start = request.GET.get('start')
    end = request.GET.get('end')
    
    ruxsats = Ruxsat.objects.filter(parking=maydon).select_related('avto')
    
    if start:
        ruxsats = ruxsats.filter(sana__date__gte=parse_date(start))
    if end:
        ruxsats = ruxsats.filter(sana__date__lte=parse_date(end))
    
    ruxsats = ruxsats.order_by('-sana')
    
    result = []
    for ruxsat in ruxsats:
        avto = ruxsat.avto
        # Получаем информацию о выезде
        chiqish = AvtoChiqish.objects.filter(avto=avto).first()
        
        # Рассчитываем сумму
        tarif = Tarif.objects.filter(parking=maydon).first()
        tarif_value = float(tarif.tarif) if tarif else 0
        days = (chiqish.chiqish.date() - avto.sana.date()).days + 1 if chiqish else 0
        total_summa = days * tarif_value
        
        result.append({
            'id': ruxsat.id,
            'avto_id': avto.id,
            'nomer': avto.nomer,
            'tip_nomi': avto.tip.tip if avto.tip else '',
            'modelavto_nomi': avto.modelavto.modelavto if avto.modelavto else '',
            'sana_ruxsat': ruxsat.sana,
            'sana_chiqish': chiqish.chiqish if chiqish else None,
            'ruxsat_fio': ruxsat.ruxsat_fio,
            'days': days,
            'total_summa': total_summa,
            'primech': ruxsat.primech
        })
    
    return Response(result)


# === CAMERA API ЧЕРЕЗ HTTPHOST ===
# Вся логика работы с камерами теперь обрабатывается через ANPRDataView


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def parking_sessions_api(request):
    """
    API для получения списка сессий пребывания (только для владельцев штрафстоянок)
    """
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    
    # Отладочная информация о фильтрах
    logger.info(f"Parking sessions API called with params: {request.GET.dict()}")
    
    parking = get_parking_for_user(request.user)
    if not parking:
        return Response({'detail': 'No parking found'}, status=404)

    status_filter = request.GET.get('status')
    start_date = request.GET.get('start')
    end_date = request.GET.get('end')
    license_plate = request.GET.get('nomer')
    payment_status_filter = request.GET.get('payment_status')
    exit_date = request.GET.get('exit_date')

    from django.db.models import Q
    from django.db.models.functions import Coalesce

    sessions = ParkingSession.objects.filter(parking=parking)

    if status_filter:
        sessions = sessions.filter(status=status_filter)

    if start_date:
        d = parse_date(start_date)
        if status_filter == 'EXITED':
            sessions = sessions.filter(exit_time__date__gte=d)
        else:
            sessions = sessions.filter(
                Q(entry_time__date__gte=d) | Q(entry_time__isnull=True, exit_time__date__gte=d)
            )

    if end_date:
        d = parse_date(end_date)
        if status_filter == 'EXITED':
            sessions = sessions.filter(exit_time__date__lte=d)
        else:
            sessions = sessions.filter(
                Q(entry_time__date__lte=d) | Q(entry_time__isnull=True, exit_time__date__lte=d)
            )

    if license_plate:
        sessions = sessions.filter(nomer__icontains=license_plate)

    if payment_status_filter:
        sessions = sessions.filter(payment_status=payment_status_filter)

    if exit_date:
        sessions = sessions.filter(exit_time__date=parse_date(exit_date))

    if status_filter == 'EXITED':
        sessions = sessions.order_by('-exit_time')
    elif status_filter == 'ACTIVE':
        sessions = sessions.order_by('-entry_time')
    else:
        sessions = sessions.order_by(Coalesce('entry_time', 'exit_time').desc())

    # Safety net: an unfiltered/unbounded query (e.g. missing a date filter)
    # must never load the entire session history into memory — this is what
    # caused a production MemoryError when a poll dropped its date bound.
    has_date_filter = bool(start_date or end_date or exit_date)
    if not has_date_filter:
        sessions = sessions[:2000]

    ctx = session_serializer_context(parking, request)
    serializer = ParkingSessionSerializer(sessions, many=True, context=ctx)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def last_anpr_event_api(request):
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    parking = get_parking_for_user(request.user)
    if not parking:
        return Response({'detail': 'No parking found'}, status=404)
    latest = ParkingSession.objects.filter(parking=parking).order_by('-updated_at').values('updated_at').first()
    ts = latest['updated_at'].isoformat() if latest else None
    return Response({'last_event': ts})


@login_required
def exit_event_stream(request):
    """Stub kept for URL compatibility — redirects to new_exits_api."""
    from django.http import JsonResponse
    return JsonResponse({'detail': 'Use /api/new-exits/ instead.'}, status=410)


def _is_vip_exit(session):
    try:
        return session.is_vip()
    except Exception:
        return False


def _serialize_new_exit(session, parking):
    try:
        is_bl = Blacklist.objects.filter(parking_id=parking.id, nomer__iexact=session.nomer).exists()
    except Exception:
        is_bl = False
    return {
        'id': session.id,
        'nomer': session.nomer,
        'entry_time': session.entry_time.isoformat() if session.entry_time else None,
        'exit_time': session.exit_time.isoformat() if session.exit_time else None,
        'calculated_amount': float(session.calculated_amount or 0),
        'payment_status': session.payment_status,
        'is_blacklisted': is_bl,
        'is_repeat': session.is_repeat,
        'entry_image_path': session.entry_image_path,
        'exit_image_path': session.exit_image_path,
    }


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def new_exits_api(request):
    """Polling endpoint: returns exits newer than since_id for the owner's parking."""
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    parking = get_parking_for_user(request.user)
    if not parking:
        return Response({'detail': 'Parking not found'}, status=404)

    try:
        since_id = int(request.GET.get('since_id', 0))
    except (ValueError, TypeError):
        since_id = 0

    if since_id == 0:
        max_id = (
            ParkingSession.objects
            .filter(parking_id=parking.id, status='EXITED')
            .order_by('-id')
            .values_list('id', flat=True)
            .first() or 0
        )
        # Anchor to "now" for future polling, but still surface any sessions
        # still waiting for confirmation (relevant when exit_manual_close=True,
        # since those are never auto-confirmed and would otherwise be lost
        # whenever the dashboard is reopened).
        pending = (
            ParkingSession.objects
            .filter(parking_id=parking.id, status='EXITED', payment_status='PENDING')
            .order_by('id')[:20]
        )
        results = [_serialize_new_exit(s, parking) for s in pending if not _is_vip_exit(s)]

        # For auto-close parkings, a session can be left stuck PENDING if its
        # originally-scheduled auto_confirm_exit_payment task never landed
        # (worker was down, missed its ETA, etc). Since the dashboard was just
        # closed while that happened, nothing will ever confirm it — reschedule
        # here so the backlog actually drains instead of piling up in the
        # operator's queue forever, waiting on a confirm that will never come.
        settings_obj = getattr(parking, 'settings', None)
        if not (settings_obj and settings_obj.exit_manual_close):
            from parking.tasks import auto_confirm_exit_payment
            window_seconds = settings_obj.exit_window_seconds if settings_obj else 10
            for s in pending:
                try:
                    auto_confirm_exit_payment.apply_async(
                        args=[s.id], countdown=window_seconds or 10
                    )
                except Exception as e:
                    logger.warning(
                        f'Failed to reschedule auto_confirm_exit_payment for session {s.id}: {e}'
                    )

        return Response({'since_id': max_id, 'exits': results})

    new_exits = list(
        ParkingSession.objects
        .filter(parking_id=parking.id, status='EXITED', id__gt=since_id)
        .order_by('id')[:20]
    )
    results = [_serialize_new_exit(s, parking) for s in new_exits if not _is_vip_exit(s)]
    new_since_id = new_exits[-1].id if new_exits else since_id
    return Response({'since_id': new_since_id, 'exits': results})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def parking_session_detail_api(request, session_id):
    """
    API для получения детальной информации о конкретной сессии
    """
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    
    parking = get_parking_for_user(request.user)
    if not parking:
        return Response({'detail': 'No parking found'}, status=404)

    try:
        session = ParkingSession.objects.get(id=session_id, parking=parking)
    except ParkingSession.DoesNotExist:
        return Response({'detail': 'Session not found'}, status=404)
    
    ctx = session_serializer_context(parking, request)
    serializer = ParkingSessionSerializer(session, context=ctx)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def parking_sessions_export_excel(request):
    """
    API для экспорта сессий в Excel
    """
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    
    parking = get_parking_for_user(request.user)
    if not parking:
        return Response({'detail': 'No parking found'}, status=404)

    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, PatternFill
        from django.http import HttpResponse
        import io
        
        from django.db.models import Q
        from django.utils import timezone as tz
        from datetime import date as _date

        license_plate = request.GET.get('nomer')
        start_date = request.GET.get('start')
        end_date = request.GET.get('end')

        # Отчёт: фильтруем по времени ВЫЕЗДА в заданном периоде
        sessions = ParkingSession.objects.filter(parking=parking, status='EXITED')
        if start_date:
            sessions = sessions.filter(exit_time__date__gte=parse_date(start_date))
        if end_date:
            sessions = sessions.filter(exit_time__date__lte=parse_date(end_date))
        if license_plate:
            sessions = sessions.filter(nomer__icontains=license_plate)
        sessions = sessions.order_by('-exit_time')

        # Предзагружаем справочники для пометок
        today = _date.today()
        vip_map = {
            n.upper(): (p or '')
            for n, p in VIPNomer.objects.filter(parking=parking).values_list('nomer', 'primech')
        }
        abonement_map = {
            a.nomer.upper(): a
            for a in Abonement.objects.filter(parking=parking, end_date__gte=today)
        }
        blacklist_set = set(
            n.upper() for n in Blacklist.objects.values_list('nomer', flat=True)
        )

        def get_special_label(session):
            nomer = session.nomer.upper()
            if nomer in blacklist_set:
                return 'ЧС'
            if nomer in vip_map:
                note = (vip_map.get(nomer) or '').strip()
                return f'VIP — {note}' if note else 'VIP'
            ab = abonement_map.get(nomer)
            if ab:
                ref = session.entry_time.date() if session.entry_time else today
                if ab.end_date >= ref:
                    return f'Абонент ({ab.get_tarif_type_display()})'
            return ''

        # Создаем Excel файл
        wb = Workbook()
        ws = wb.active
        ws.title = "Отчёт по выездам"

        # Заголовки
        headers = [
            'Номер авто', 'Статус', 'Время въезда', 'Время выезда',
            'Дней', 'Сумма', 'Повтор', 'Категория', 'Устройство въезда', 'Устройство выезда', 'Примечания'
        ]

        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_alignment = Alignment(horizontal="center")

        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment

        # Данные
        total_amount = 0.0
        total_sessions = 0
        for row, session in enumerate(sessions, 2):
            amount = float(session.calculated_amount or session.calculate_amount())
            total_amount += amount
            total_sessions += 1
            ws.cell(row=row, column=1, value=session.nomer)
            ws.cell(row=row, column=2, value=session.get_status_display())
            ws.cell(row=row, column=3, value=session.entry_time.strftime('%d.%m.%Y %H:%M') if session.entry_time else '')
            ws.cell(row=row, column=4, value=session.exit_time.strftime('%d.%m.%Y %H:%M') if session.exit_time else '')
            ws.cell(row=row, column=5, value=session.calculate_days())
            ws.cell(row=row, column=6, value=amount)
            ws.cell(row=row, column=7, value='Да' if session.is_repeat else '')
            ws.cell(row=row, column=8, value=get_special_label(session))
            ws.cell(row=row, column=9, value=session.entry_device_serial or '')
            ws.cell(row=row, column=10, value=session.exit_device_serial or '')
            ws.cell(row=row, column=11, value=session.notes or '')

        # Итоговая строка
        total_row = total_sessions + 2
        total_font = Font(bold=True)
        total_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
        ws.cell(row=total_row, column=1, value=f'Итого: {total_sessions} авто').font = total_font
        amount_cell = ws.cell(row=total_row, column=6, value=total_amount)
        amount_cell.font = total_font
        for col in range(1, 12):
            ws.cell(row=total_row, column=col).fill = total_fill

        # Автоширина столбцов
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except Exception:
                    pass
            ws.column_dimensions[column_letter].width = min(max_length + 2, 50)
        
        # Создаем HTTP response с Excel файлом
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)
        
        response = HttpResponse(
            output.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
        filename = f"parking_sessions_{parking.nomi}_{timezone.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        return response
        
    except ImportError:
        return Response({
            'status': 'error', 
            'message': 'openpyxl library not installed. Please install it: pip install openpyxl'
        }, status=500)
    except Exception as e:
        logger.error(f'Excel export error: {str(e)}')
        return Response({
            'status': 'error',
            'message': 'Ошибка при создании Excel файла',
            'detail': str(e)
        }, status=500)


@login_required
def parking_sessions_page(request):
    """
    Страница управления сессиями парковки для владельца штрафстоянки
    """
    if not is_owner(request.user):
        return HttpResponseRedirect('/dashboard/')
    
    return render(request, 'dashboard/parking_sessions.html', {'user': request.user})


@csrf_exempt
@login_required
def paid_tarif_list_create(request):
    parking = get_parking_for_user(request.user)
    if not parking:
        return JsonResponse({'error': 'No parking assigned'}, status=403)

    if request.method == 'GET':
        tarifs = PaidParkingTarif.objects.filter(parking=parking)
        data = PaidParkingTarifSerializer(tarifs, many=True).data
        return JsonResponse(list(data), safe=False)

    elif request.method == 'POST':
        import json
        body = json.loads(request.body)
        body['parking'] = parking.id
        serializer = PaidParkingTarifSerializer(data=body)
        if serializer.is_valid():
            serializer.save()
            from django.core.cache import cache
            cache.delete(f'tarifs_{parking.id}')
            return JsonResponse(serializer.data, status=201)
        return JsonResponse(serializer.errors, status=400)

    return JsonResponse({'error': 'Method not allowed'}, status=405)


@csrf_exempt
@login_required
def paid_tarif_update_delete(request, pk):
    parking = get_parking_for_user(request.user)
    if not parking:
        return JsonResponse({'error': 'No parking assigned'}, status=403)

    try:
        tarif = PaidParkingTarif.objects.get(pk=pk, parking=parking)
    except PaidParkingTarif.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    if request.method == 'PUT':
        import json
        body = json.loads(request.body)
        body['parking'] = parking.id
        serializer = PaidParkingTarifSerializer(tarif, data=body)
        if serializer.is_valid():
            serializer.save()
            from django.core.cache import cache
            cache.delete(f'tarifs_{parking.id}')
            return JsonResponse(serializer.data)
        return JsonResponse(serializer.errors, status=400)

    elif request.method == 'DELETE':
        from django.core.cache import cache
        cache.delete(f'tarifs_{parking.id}')
        tarif.delete()
        return JsonResponse({'status': 'deleted'})

    return JsonResponse({'error': 'Method not allowed'}, status=405)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
@csrf_exempt
def vip_nomer_api(request):
    """VIP номера для текущей парковки владельца"""
    parking = get_parking_for_user(request.user)
    if not parking:
        return Response({'error': 'No parking assigned'}, status=403)

    if request.method == 'GET':
        items = VIPNomer.objects.filter(parking=parking).order_by('nomer')
        return Response(VIPNomerSerializer(items, many=True).data)

    if request.method == 'POST':
        data = request.data.copy()
        data['parking'] = parking.id
        data['nomer'] = data.get('nomer', '').replace(' ', '').upper()
        serializer = VIPNomerSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            from django.core.cache import cache
            cache.delete(f'vip_map_{parking.id}')
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def vip_nomer_detail_api(request, pk):
    parking = get_parking_for_user(request.user)
    if not parking:
        return Response({'error': 'No parking assigned'}, status=403)
    try:
        item = VIPNomer.objects.get(pk=pk, parking=parking)
    except VIPNomer.DoesNotExist:
        return Response({'error': 'Not found'}, status=404)
    from django.core.cache import cache
    cache.delete(f'vip_map_{parking.id}')
    item.delete()
    return Response(status=204)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
@csrf_exempt
def paid_tarif_by_parking(request):
    parking_id = request.GET.get('parking')
    if not parking_id:
        return Response({'error': 'parking parameter required'}, status=400)
    try:
        parking = Parking.objects.get(pk=parking_id)
    except Parking.DoesNotExist:
        return Response({'error': 'Parking not found'}, status=404)

    if request.method == 'GET':
        tarifs = PaidParkingTarif.objects.filter(parking=parking)
        return Response(PaidParkingTarifSerializer(tarifs, many=True).data)

    if request.method == 'POST':
        data = request.data.copy()
        data['parking'] = parking.id
        serializer = PaidParkingTarifSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)


@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def paid_tarif_by_parking_detail(request, pk):
    try:
        tarif = PaidParkingTarif.objects.get(pk=pk)
    except PaidParkingTarif.DoesNotExist:
        return Response({'error': 'Not found'}, status=404)

    if request.method == 'PUT':
        data = request.data.copy()
        data['parking'] = tarif.parking_id
        serializer = PaidParkingTarifSerializer(tarif, data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

    if request.method == 'DELETE':
        tarif.delete()
        return Response(status=204)


@csrf_exempt
@login_required
def blacklist_free_session_api(request, session_id):
    """Add plate to blacklist and mark session as free + confirmed."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    parking = get_parking_for_user(request.user)
    if not parking:
        return JsonResponse({'error': 'No parking assigned'}, status=403)

    try:
        session = ParkingSession.objects.get(pk=session_id, parking=parking)
    except ParkingSession.DoesNotExist:
        return JsonResponse({'error': 'Session not found'}, status=404)

    import json as _json
    try:
        body = _json.loads(request.body) if request.body else {}
    except Exception:
        body = {}
    reason = body.get('reason', 'Chiqishda qo\'shildi')

    Blacklist.objects.get_or_create(
        parking=parking,
        nomer=session.nomer.upper().strip(),
        defaults={'reason': reason}
    )

    session.calculated_amount = 0
    session.payment_status = 'CONFIRMED'
    session.payment_confirmed_at = timezone.now()
    session.payment_confirmed_by = request.user
    session.save()
    broadcast_exit_payment_update(session)

    return JsonResponse({'status': 'ok', 'session_id': session.id})


@csrf_exempt
@login_required
def free_session_api(request, session_id):
    """Mark session as free (amount=0, confirmed) without blacklisting — Imtiyoz."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    parking = get_parking_for_user(request.user)
    if not parking:
        return JsonResponse({'error': 'No parking assigned'}, status=403)
    try:
        session = ParkingSession.objects.get(pk=session_id, parking=parking)
    except ParkingSession.DoesNotExist:
        return JsonResponse({'error': 'Session not found'}, status=404)
    session.calculated_amount = 0
    session.payment_status = 'CONFIRMED'
    session.payment_confirmed_at = timezone.now()
    session.payment_confirmed_by = request.user
    session.save()
    broadcast_exit_payment_update(session)
    return JsonResponse({'status': 'ok', 'session_id': session.id})


@csrf_exempt
@login_required
def confirm_payment(request, session_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    parking = get_parking_for_user(request.user)
    if not parking:
        return JsonResponse({'error': 'No parking assigned'}, status=403)

    try:
        session = ParkingSession.objects.get(pk=session_id, parking=parking)
    except ParkingSession.DoesNotExist:
        return JsonResponse({'error': 'Session not found'}, status=404)

    already_confirmed = session.payment_status == 'CONFIRMED'

    payment_type = None
    try:
        body = json.loads(request.body)
        payment_type = body.get('payment_type') or None
    except Exception:
        pass

    session, fiscal_warning = confirm_session_payment(session, payment_type=payment_type, user=request.user)

    resp = {'status': 'confirmed', 'session_id': session.id}
    if already_confirmed:
        resp['already'] = True
    if fiscal_warning:
        resp['fiscal_warning'] = fiscal_warning
    return JsonResponse(resp)


@login_required
def regional_dashboard_view(request):
    """Dashboard for admin/viloyat/shahar users."""
    if not is_regional_user(request.user):
        if is_owner(request.user):
            return HttpResponseRedirect('/owner-dashboard/')
        return HttpResponseRedirect('/login/')
    return render(request, 'dashboard/regional_dashboard.html', {'user': request.user})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def regional_stats_api(request):
    """Aggregated stats for all parkings accessible by this user."""
    from django.db.models import Sum, Count
    if not is_regional_user(request.user):
        return Response({'detail': 'Forbidden'}, status=403)

    parkings = get_parkings_for_user(request.user)

    start_param = request.GET.get('start')
    end_param = request.GET.get('end')
    today = datetime.now().date()

    try:
        start_date = datetime.strptime(start_param, '%Y-%m-%d').date() if start_param else today
    except Exception:
        start_date = today
    try:
        end_date = datetime.strptime(end_param, '%Y-%m-%d').date() if end_param else today
    except Exception:
        end_date = today

    parking_id = request.GET.get('parking_id')
    if parking_id:
        try:
            parkings = parkings.filter(id=int(parking_id))
        except (ValueError, TypeError):
            pass

    parking_list = list(parkings.select_related('viloyat', 'tumanshahar'))
    parking_ids = [p.id for p in parking_list]

    # Half-open datetime ranges instead of `__date=` lookups so these filters
    # can actually use the indexes on entry_time/exit_time (a DATE() wrapper
    # on the column defeats a plain btree index on Postgres).
    today_start = datetime.combine(today, datetime.min.time())
    today_end = today_start + timedelta(days=1)
    period_start = datetime.combine(start_date, datetime.min.time())
    period_end = datetime.combine(end_date, datetime.min.time()) + timedelta(days=1)

    # Grouped aggregates (one query per metric, covering every accessible
    # parking at once) instead of ~10 queries per parking — the previous
    # per-parking loop turned into hundreds of queries for regional/admin
    # users and was timing out at the reverse proxy (504).
    active_by_parking = dict(
        ParkingSession.objects.filter(parking_id__in=parking_ids, status='ACTIVE')
        .values_list('parking_id').annotate(c=Count('id')).values_list('parking_id', 'c')
    )
    device_by_parking = dict(
        Devices.objects.filter(parking_id__in=parking_ids)
        .values_list('parking_id').annotate(c=Count('id')).values_list('parking_id', 'c')
    )
    entries_today_by_parking = dict(
        ParkingSession.objects.filter(
            parking_id__in=parking_ids, entry_time__gte=today_start, entry_time__lt=today_end
        ).values_list('parking_id').annotate(c=Count('id')).values_list('parking_id', 'c')
    )
    exits_today_by_parking = {
        row['parking_id']: row for row in
        ParkingSession.objects.filter(
            parking_id__in=parking_ids, status='EXITED',
            exit_time__gte=today_start, exit_time__lt=today_end,
        ).values('parking_id').annotate(c=Count('id'), revenue=Sum('calculated_amount'))
    }
    paid_today_by_parking = dict(
        ParkingSession.objects.filter(
            parking_id__in=parking_ids, status='EXITED', calculated_amount__gt=0,
            exit_time__gte=today_start, exit_time__lt=today_end,
        ).values_list('parking_id').annotate(c=Count('id')).values_list('parking_id', 'c')
    )
    entries_period_by_parking = dict(
        ParkingSession.objects.filter(
            parking_id__in=parking_ids, entry_time__gte=period_start, entry_time__lt=period_end
        ).values_list('parking_id').annotate(c=Count('id')).values_list('parking_id', 'c')
    )
    exits_period_by_parking = {
        row['parking_id']: row for row in
        ParkingSession.objects.filter(
            parking_id__in=parking_ids, status='EXITED',
            exit_time__gte=period_start, exit_time__lt=period_end,
        ).values('parking_id').annotate(c=Count('id'), revenue=Sum('calculated_amount'))
    }

    # Camera offline-time breakdown is a per-device external API call — only
    # compute it when explicitly requested for a report/export, never on the
    # 30s auto-polled dashboard call (see the query-count comment above; the
    # same 504 risk applies to N external HTTP calls as to N DB queries).
    include_offline = request.GET.get('include_offline') == '1'
    offline_by_parking = _parkings_offline_time(parking_ids, start_date, end_date) if include_offline else {}

    result = []
    totals = dict(active=0, entries_today=0, exits_today=0, revenue_today=0.0,
                  paid_exits_today=0, free_exits_today=0,
                  entries_period=0, exits_period=0, revenue_period=0.0, total_devices=0,
                  offline_work_period=0.0, offline_nonwork_period=0.0)

    for p in parking_list:
        active_count = active_by_parking.get(p.id, 0)
        device_count = device_by_parking.get(p.id, 0)
        entries_today = entries_today_by_parking.get(p.id, 0)
        exits_today_row = exits_today_by_parking.get(p.id)
        exits_today = exits_today_row['c'] if exits_today_row else 0
        revenue_today = float((exits_today_row['revenue'] if exits_today_row else 0) or 0)
        paid_exits_today = paid_today_by_parking.get(p.id, 0)
        free_exits_today = exits_today - paid_exits_today

        entries_period = entries_period_by_parking.get(p.id, 0)
        exits_period_row = exits_period_by_parking.get(p.id)
        exits_period = exits_period_row['c'] if exits_period_row else 0
        revenue_period = float((exits_period_row['revenue'] if exits_period_row else 0) or 0)

        totals['active'] += active_count
        totals['total_devices'] += device_count
        totals['entries_today'] += entries_today
        totals['exits_today'] += exits_today
        totals['revenue_today'] += revenue_today
        totals['paid_exits_today'] += paid_exits_today
        totals['free_exits_today'] += free_exits_today
        totals['entries_period'] += entries_period
        totals['exits_period'] += exits_period
        totals['revenue_period'] += revenue_period

        row = {
            'id': p.id,
            'nomi': p.nomi,
            'viloyat': p.viloyat.viloyat if p.viloyat else '—',
            'tumanshahar': p.tumanshahar.tumanshahar if p.tumanshahar else '—',
            'adres': p.adres or '—',
            'telefon': p.telefon or '—',
            'isactive': p.isactive,
            'active_count': active_count,
            'device_count': device_count,
            'entries_today': entries_today,
            'exits_today': exits_today,
            'revenue_today': revenue_today,
            'paid_exits_today': paid_exits_today,
            'free_exits_today': free_exits_today,
            'entries_period': entries_period,
            'exits_period': exits_period,
            'revenue_period': revenue_period,
        }
        if include_offline:
            off = offline_by_parking.get(p.id, {'work': 0.0, 'nonwork': 0.0})
            row['offline_work_period'] = off['work']
            row['offline_nonwork_period'] = off['nonwork']
            totals['offline_work_period'] += off['work']
            totals['offline_nonwork_period'] += off['nonwork']
        result.append(row)

    return Response({
        'total_parkings': len(result),
        'start_date': str(start_date),
        'end_date': str(end_date),
        **totals,
        'parkings': result,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def regional_stats_export_excel(request):
    """Excel export for regional stats."""
    from django.db.models import Sum
    if not is_regional_user(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, PatternFill, numbers
        from django.http import HttpResponse
        import io

        parkings = get_parkings_for_user(request.user)
        start_param = request.GET.get('start')
        end_param = request.GET.get('end')
        today = datetime.now().date()
        try:
            start_date = datetime.strptime(start_param, '%Y-%m-%d').date() if start_param else today
        except Exception:
            start_date = today
        try:
            end_date = datetime.strptime(end_param, '%Y-%m-%d').date() if end_param else today
        except Exception:
            end_date = today

        wb = Workbook()
        ws = wb.active
        ws.title = "Отчёт по парковкам"

        hdr_font = Font(bold=True, color='FFFFFF')
        hdr_fill = PatternFill(start_color='1d4ed8', end_color='1d4ed8', fill_type='solid')
        center = Alignment(horizontal='center')
        total_fill = PatternFill(start_color='dbeafe', end_color='dbeafe', fill_type='solid')

        period_label = f'{start_date.strftime("%d.%m.%Y")} — {end_date.strftime("%d.%m.%Y")}'
        headers = ['#', 'Парковка', 'Вилоят', 'Шаҳар/Туман', 'Адрес',
                   'Активных сейчас', 'Въездов сегодня', 'Выездов сегодня', 'Выручка сегодня (сум)',
                   f'Въездов ({period_label})', f'Выездов ({period_label})', f'Выручка ({period_label}, сум)',
                   'Отключение камер в раб. время', 'Отключение камер в нераб. время']
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.font = hdr_font; cell.fill = hdr_fill; cell.alignment = center

        from django.db.models import Count

        parking_list = list(parkings.select_related('viloyat', 'tumanshahar'))
        parking_ids = [p.id for p in parking_list]
        today_start = datetime.combine(today, datetime.min.time())
        today_end = today_start + timedelta(days=1)
        period_start = datetime.combine(start_date, datetime.min.time())
        period_end = datetime.combine(end_date, datetime.min.time()) + timedelta(days=1)

        active_by_parking = dict(
            ParkingSession.objects.filter(parking_id__in=parking_ids, status='ACTIVE')
            .values_list('parking_id').annotate(c=Count('id')).values_list('parking_id', 'c')
        )
        entries_today_by_parking = dict(
            ParkingSession.objects.filter(
                parking_id__in=parking_ids, entry_time__gte=today_start, entry_time__lt=today_end
            ).values_list('parking_id').annotate(c=Count('id')).values_list('parking_id', 'c')
        )
        exits_today_by_parking = {
            row['parking_id']: row for row in
            ParkingSession.objects.filter(
                parking_id__in=parking_ids, status='EXITED',
                exit_time__gte=today_start, exit_time__lt=today_end,
            ).values('parking_id').annotate(c=Count('id'), revenue=Sum('calculated_amount'))
        }
        entries_period_by_parking = dict(
            ParkingSession.objects.filter(
                parking_id__in=parking_ids, entry_time__gte=period_start, entry_time__lt=period_end
            ).values_list('parking_id').annotate(c=Count('id')).values_list('parking_id', 'c')
        )
        exits_period_by_parking = {
            row['parking_id']: row for row in
            ParkingSession.objects.filter(
                parking_id__in=parking_ids, status='EXITED',
                exit_time__gte=period_start, exit_time__lt=period_end,
            ).values('parking_id').annotate(c=Count('id'), revenue=Sum('calculated_amount'))
        }

        offline_by_parking = _parkings_offline_time(parking_ids, start_date, end_date)

        tot = dict(active=0, et=0, xt=0, rt=0.0, ep=0, xp=0, rp=0.0, ow=0.0, onw=0.0)
        for row_i, p in enumerate(parking_list, 2):
            active_count = active_by_parking.get(p.id, 0)
            et = entries_today_by_parking.get(p.id, 0)
            xrow = exits_today_by_parking.get(p.id)
            xt = xrow['c'] if xrow else 0
            rt = float((xrow['revenue'] if xrow else 0) or 0)
            ep = entries_period_by_parking.get(p.id, 0)
            xprow = exits_period_by_parking.get(p.id)
            xp = xprow['c'] if xprow else 0
            rp = float((xprow['revenue'] if xprow else 0) or 0)
            off = offline_by_parking.get(p.id, {'work': 0.0, 'nonwork': 0.0})
            ow, onw = off['work'], off['nonwork']
            tot['active']+=active_count; tot['et']+=et; tot['xt']+=xt; tot['rt']+=rt
            tot['ep']+=ep; tot['xp']+=xp; tot['rp']+=rp; tot['ow']+=ow; tot['onw']+=onw
            for col, val in enumerate([row_i-1, p.nomi,
                p.viloyat.viloyat if p.viloyat else '', p.tumanshahar.tumanshahar if p.tumanshahar else '',
                p.adres or '', active_count, et, xt, rt, ep, xp, rp,
                _format_duration_ru(ow), _format_duration_ru(onw)], 1):
                ws.cell(row=row_i, column=col, value=val)

        last = ws.max_row + 1
        ws.cell(row=last, column=2, value='ИТОГО').font = Font(bold=True)
        for col, val in enumerate([tot['active'], tot['et'], tot['xt'], tot['rt'],
                                    tot['ep'], tot['xp'], tot['rp'],
                                    _format_duration_ru(tot['ow']), _format_duration_ru(tot['onw'])], 6):
            c = ws.cell(row=last, column=col, value=val)
            c.font = Font(bold=True); c.fill = total_fill

        for column in ws.columns:
            max_len = max((len(str(c.value or '')) for c in column), default=0)
            ws.column_dimensions[column[0].column_letter].width = min(max_len + 3, 40)

        out = io.BytesIO(); wb.save(out); out.seek(0)
        resp = HttpResponse(out.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        resp['Content-Disposition'] = f'attachment; filename="report_{start_date}_{end_date}.xlsx"'
        return resp
    except ImportError:
        return Response({'error': 'openpyxl not installed'}, status=500)
    except Exception as e:
        logger.error(f'Regional Excel export error: {e}')
        return Response({'error': str(e)}, status=500)


def _device_status_api_get(path):
    """
    Server-side call to the external device status/history service.
    DEVICE_API_TOKEN never leaves the backend — the dashboard only ever
    talks to our own session-authenticated endpoints below.
    """
    if not settings.DEVICE_API_TOKEN:
        logger.error('DEVICE_API_TOKEN is not configured — cannot reach device status API')
        return None, 'not_configured'
    base = settings.DEVICE_STATUS_API_BASE_URL.rstrip('/')
    try:
        resp = requests.get(
            f'{base}{path}',
            headers={'Authorization': f'Bearer {settings.DEVICE_API_TOKEN}'},
            timeout=5,
        )
    except requests.RequestException as e:
        logger.error(f'Device status API request failed ({path}): {e}')
        return None, 'unreachable'
    if resp.status_code == 404:
        return None, 'not_found'
    if not resp.ok:
        logger.error(f'Device status API returned {resp.status_code} for {path}')
        return None, 'upstream_error'
    try:
        return resp.json(), None
    except ValueError:
        return None, 'upstream_error'


def _parse_event_dt(at_str):
    """Parse a device-history event timestamp to naive local (Asia/Samarkand) time."""
    if not at_str:
        return None
    try:
        dt = datetime.fromisoformat(at_str.replace('Z', '+00:00'))
    except ValueError:
        return None
    if dt.tzinfo is not None:
        from zoneinfo import ZoneInfo
        dt = dt.astimezone(ZoneInfo('Asia/Samarkand')).replace(tzinfo=None)
    return dt


def _split_seconds_by_work_hours(start_dt, end_dt, work_start, work_end):
    """Split [start_dt, end_dt) into (work_seconds, nonwork_seconds) using a daily
    work_start/work_end window (same day-window logic as ParkingSession.calculate_amount,
    including overnight shifts where work_start > work_end)."""
    total = (end_dt - start_dt).total_seconds()
    if total <= 0:
        return 0.0, 0.0
    if not work_start or not work_end or work_start == work_end:
        return total, 0.0

    overnight = work_start > work_end
    work_seconds = 0.0
    d = start_dt.date() - timedelta(days=1)
    last_date = end_dt.date() + timedelta(days=1)
    while d <= last_date:
        if overnight:
            w_start = datetime.combine(d, work_start)
            w_end = datetime.combine(d + timedelta(days=1), work_end)
        else:
            w_start = datetime.combine(d, work_start)
            w_end = datetime.combine(d, work_end)
        overlap_start = max(start_dt, w_start)
        overlap_end = min(end_dt, w_end)
        if overlap_end > overlap_start:
            work_seconds += (overlap_end - overlap_start).total_seconds()
        d += timedelta(days=1)
    work_seconds = min(work_seconds, total)
    return work_seconds, total - work_seconds


def _device_offline_seconds(events, period_start, period_end, work_start, work_end):
    """Sum offline duration within [period_start, period_end), split into
    (work_seconds, nonwork_seconds), from a chronological list of
    {'state': 'online'|'offline', 'at': iso timestamp} events."""
    work_total = 0.0
    nonwork_total = 0.0
    offline_start = None
    for ev in events:
        at = _parse_event_dt(ev.get('at'))
        if at is None:
            continue
        if ev.get('state') == 'offline':
            if offline_start is None:
                offline_start = at
        else:
            if offline_start is not None:
                seg_start = max(offline_start, period_start)
                seg_end = min(at, period_end)
                if seg_end > seg_start:
                    w, nw = _split_seconds_by_work_hours(seg_start, seg_end, work_start, work_end)
                    work_total += w; nonwork_total += nw
                offline_start = None
    if offline_start is not None:
        seg_start = max(offline_start, period_start)
        if period_end > seg_start:
            w, nw = _split_seconds_by_work_hours(seg_start, period_end, work_start, work_end)
            work_total += w; nonwork_total += nw
    return work_total, nonwork_total


def _parkings_offline_time(parking_ids, start_date, end_date):
    """Camera offline time (seconds) during work vs non-work hours, per parking,
    for the inclusive [start_date, end_date] period. Queries the external device
    status service once per camera (in parallel) — only call this for explicit
    report/export requests, never from the polled live-dashboard endpoint."""
    from concurrent.futures import ThreadPoolExecutor, as_completed

    result = {pid: {'work': 0.0, 'nonwork': 0.0} for pid in parking_ids}
    period_start = datetime.combine(start_date, datetime.min.time())
    period_end = min(datetime.combine(end_date, datetime.min.time()) + timedelta(days=1), datetime.now())
    if period_end <= period_start:
        return result

    devices = list(
        Devices.objects.filter(parking_id__in=parking_ids)
        .exclude(serial__isnull=True).exclude(serial='')
    )
    if not devices:
        return result
    settings_by_parking = {s.parking_id: s for s in ParkingSettings.objects.filter(parking_id__in=parking_ids)}

    def fetch(device):
        path = f'/api/v1/devices/{device.serial}/history?date_from={start_date}&date_to={end_date}'
        data, error = _device_status_api_get(path)
        if error or not data:
            return device.parking_id, 0.0, 0.0
        events = sorted((data.get('events') or []), key=lambda e: e.get('at') or '')
        ps = settings_by_parking.get(device.parking_id)
        work_s, nonwork_s = _device_offline_seconds(
            events, period_start, period_end,
            ps.work_start if ps else None, ps.work_end if ps else None,
        )
        return device.parking_id, work_s, nonwork_s

    with ThreadPoolExecutor(max_workers=8) as ex:
        futures = [ex.submit(fetch, d) for d in devices]
        for fut in as_completed(futures):
            try:
                pid, work_s, nonwork_s = fut.result()
            except Exception as e:
                logger.error(f'Offline-time fetch failed: {e}')
                continue
            if pid in result:
                result[pid]['work'] += work_s
                result[pid]['nonwork'] += nonwork_s
    return result


def _format_duration_ru(seconds):
    seconds = int(seconds or 0)
    h, rem = divmod(seconds, 3600)
    m, _s = divmod(rem, 60)
    if h:
        return f'{h}ч {m}мин'
    if m:
        return f'{m}мин'
    return f'{seconds}с'


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def parking_device_status_api(request, parking_id):
    """Online/offline status of every camera device of one parking (regional dashboard)."""
    if not is_regional_user(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    if not get_parkings_for_user(request.user).filter(id=parking_id).exists():
        return Response({'detail': 'Forbidden'}, status=403)

    devices = Devices.objects.filter(parking_id=parking_id).order_by('id')
    result = []
    for d in devices:
        entry = {
            'device_id': d.id,
            'serial': d.serial or '',
            'device_type': d.device_type,
            'device_direction': d.device_direction,
            'primech': d.primech or '',
        }
        if not d.serial:
            entry['error'] = 'no_serial'
            result.append(entry)
            continue
        data, error = _device_status_api_get(f'/api/v1/devices/{d.serial}/status')
        if error:
            entry['error'] = error
        else:
            # The live API returns a single {"isup_id": ..., "device": {...}}
            # object rather than the documented {"devices": [...]} array —
            # normalize both shapes to a list for the frontend.
            if 'devices' in data:
                entry['devices'] = data.get('devices') or []
            elif 'device' in data:
                entry['devices'] = [{**data['device'], 'isup_id': data.get('isup_id')}]
            else:
                entry['devices'] = []
        result.append(entry)

    return Response({'parking_id': int(parking_id), 'devices': result})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def device_status_history_api(request, device_id):
    """Online/offline transition history of one camera device (regional dashboard)."""
    if not is_regional_user(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    try:
        device = Devices.objects.get(pk=device_id)
    except Devices.DoesNotExist:
        return Response({'detail': 'Not found'}, status=404)
    if not get_parkings_for_user(request.user).filter(id=device.parking_id).exists():
        return Response({'detail': 'Forbidden'}, status=403)
    if not device.serial:
        return Response({'detail': 'Device has no serial number'}, status=400)

    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    query = []
    if date_from:
        query.append(f'date_from={date_from}')
    if date_to:
        query.append(f'date_to={date_to}')
    path = f'/api/v1/devices/{device.serial}/history'
    if query:
        path += '?' + '&'.join(query)

    data, error = _device_status_api_get(path)
    if error == 'not_found':
        return Response({'detail': 'Device not found for this serial'}, status=404)
    if error == 'not_configured':
        return Response({'detail': 'Device status API is not configured'}, status=500)
    if error:
        return Response({'detail': 'Device status service unavailable'}, status=502)
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def device_history_export_excel(request, device_id):
    """Excel export of one camera device's online/offline history (regional dashboard)."""
    if not is_regional_user(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    try:
        device = Devices.objects.select_related('parking').get(pk=device_id)
    except Devices.DoesNotExist:
        return Response({'detail': 'Not found'}, status=404)
    if not get_parkings_for_user(request.user).filter(id=device.parking_id).exists():
        return Response({'detail': 'Forbidden'}, status=403)
    if not device.serial:
        return Response({'detail': 'Device has no serial number'}, status=400)

    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    query = []
    if date_from:
        query.append(f'date_from={date_from}')
    if date_to:
        query.append(f'date_to={date_to}')
    path = f'/api/v1/devices/{device.serial}/history'
    if query:
        path += '?' + '&'.join(query)

    data, error = _device_status_api_get(path)
    if error == 'not_found':
        return Response({'detail': 'Device not found for this serial'}, status=404)
    if error == 'not_configured':
        return Response({'detail': 'Device status API is not configured'}, status=500)
    if error:
        return Response({'detail': 'Device status service unavailable'}, status=502)

    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, PatternFill
        from django.http import HttpResponse
        import io

        events = (data or {}).get('events') or []

        wb = Workbook()
        ws = wb.active
        ws.title = "История камеры"

        hdr_font = Font(bold=True, color='FFFFFF')
        hdr_fill = PatternFill(start_color='1d4ed8', end_color='1d4ed8', fill_type='solid')
        center = Alignment(horizontal='center')
        info_font = Font(bold=True)

        period_label = f'{date_from} — {date_to}' if (date_from or date_to) else 'весь период'
        ws.cell(row=1, column=1, value='Парковка').font = info_font
        ws.cell(row=1, column=2, value=device.parking.nomi if device.parking else '—')
        ws.cell(row=2, column=1, value='Камера (серийный номер)').font = info_font
        ws.cell(row=2, column=2, value=device.serial)
        ws.cell(row=3, column=1, value='Период истории').font = info_font
        ws.cell(row=3, column=2, value=period_label)
        ws.cell(row=4, column=1, value='Дата экспорта').font = info_font
        ws.cell(row=4, column=2, value=datetime.now().strftime('%d.%m.%Y %H:%M:%S'))

        header_row = 6
        headers = ['Состояние', 'Время события', 'Причина']
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=header_row, column=col, value=h)
            cell.font = hdr_font; cell.fill = hdr_fill; cell.alignment = center

        for row_i, ev in enumerate(events, header_row + 1):
            state = ev.get('state')
            state_label = 'Онлайн' if state == 'online' else 'Оффлайн'
            at_dt = _parse_event_dt(ev.get('at'))
            at_label = at_dt.strftime('%d.%m.%Y %H:%M:%S') if at_dt else (ev.get('at') or '')
            ws.cell(row=row_i, column=1, value=state_label)
            ws.cell(row=row_i, column=2, value=at_label)
            ws.cell(row=row_i, column=3, value=ev.get('reason') or '')

        for column in ws.columns:
            max_len = max((len(str(c.value or '')) for c in column), default=0)
            ws.column_dimensions[column[0].column_letter].width = min(max_len + 3, 50)

        out = io.BytesIO(); wb.save(out); out.seek(0)
        resp = HttpResponse(out.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        parking_label = (device.parking.nomi if device.parking else 'parking').replace('"', '')
        resp['Content-Disposition'] = f'attachment; filename="camera_history_{parking_label}_{device.serial}.xlsx"'
        return resp
    except ImportError:
        return Response({'error': 'openpyxl not installed'}, status=500)
    except Exception as e:
        logger.error(f'Device history Excel export error: {e}')
        return Response({'error': str(e)}, status=500)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def vip_export_allowlist(request):
    """Export VIP numbers as Hikvision AllowList .xls for camera import."""
    parking = get_parking_for_user(request.user)
    if not parking:
        return Response({'error': 'No parking found'}, status=404)

    try:
        import xlwt
        from django.http import HttpResponse
        import io

        vip_items = VIPNomer.objects.filter(parking=parking).order_by('nomer')

        wb = xlwt.Workbook(encoding='utf-8')
        ws = wb.add_sheet('sheet1')

        bold = xlwt.easyxf('font: bold true')
        headers = ['Plate No', 'List Type', 'Card No', 'Start Time', 'End Time']
        for col, h in enumerate(headers):
            ws.write(0, col, h, bold)

        start_time = '2026-01-01T00:00:00+05:00'
        end_time   = '2030-12-31T23:59:59+05:00'

        for idx, item in enumerate(vip_items, start=1):
            ws.write(idx, 0, item.nomer.upper())
            ws.write(idx, 1, 'Allowlist')
            ws.write(idx, 2, f'z{idx}')
            ws.write(idx, 3, start_time)
            ws.write(idx, 4, end_time)

        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)

        resp = HttpResponse(buf.read(), content_type='application/vnd.ms-excel')
        resp['Content-Disposition'] = 'attachment; filename="vip_allowlist.xls"'
        return resp

    except Exception as e:
        logger.error(f'VIP allowlist export error: {e}')
        return Response({'error': str(e)}, status=500)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def viloyat_list_api(request):
    """List of viloyats with their parkings count — for regional dashboard filters."""
    items = Viloyat.objects.annotate(parking_count=models.Count('parking')).values(
        'id', 'viloyat', 'parking_count'
    )
    return Response(list(items))


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
@csrf_exempt
def blacklist_api(request):
    """Чёрный список номеров для текущей парковки"""
    parking = get_parking_for_user(request.user)
    if not parking:
        return Response({'error': 'No parking assigned'}, status=403)

    if request.method == 'GET':
        items = Blacklist.objects.filter(parking=parking).order_by('nomer')
        return Response(BlacklistSerializer(items, many=True).data)

    if request.method == 'POST':
        data = request.data.copy()
        data['parking'] = parking.id
        data['nomer'] = data.get('nomer', '').replace(' ', '').upper()
        serializer = BlacklistSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            from django.core.cache import cache
            cache.delete('blacklist_set_global')
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def blacklist_detail_api(request, pk):
    parking = get_parking_for_user(request.user)
    if not parking:
        return Response({'error': 'No parking assigned'}, status=403)
    try:
        item = Blacklist.objects.get(pk=pk, parking=parking)
    except Blacklist.DoesNotExist:
        return Response({'error': 'Not found'}, status=404)
    from django.core.cache import cache
    cache.delete('blacklist_set_global')
    item.delete()
    return Response(status=204)


@api_view(['GET', 'POST', 'PUT'])
@permission_classes([IsAuthenticated])
@csrf_exempt
def parking_settings_api(request):
    """Настройки парковки (режим работы, авто-закрытие)"""
    parking = None
    parking_id = request.GET.get('parking') or request.data.get('parking')

    # Regional/admin users: allow picking a parking explicitly (must be accessible)
    if is_regional_user(request.user):
        accessible = get_parkings_for_user(request.user)
        if parking_id:
            try:
                parking = accessible.get(pk=int(parking_id))
            except Exception:
                return Response({'error': 'Parking not found or not accessible'}, status=403)
        else:
            # If exactly one parking is accessible, use it; otherwise require explicit parking param.
            if accessible.count() == 1:
                parking = accessible.first()
            else:
                return Response({'error': 'parking parameter required'}, status=400)
    else:
        # Owner/parking users: work with their own parking
        parking = get_parking_for_user(request.user)
        if not parking and parking_id and is_owner(request.user):
            # Fallback for owners: allow explicit parking id if it belongs to this owner
            try:
                parking = Parking.objects.get(pk=int(parking_id), user=request.user)
            except Exception:
                return Response({'error': 'Parking not found or not accessible'}, status=403)
        if not parking:
            return Response({'error': 'No parking assigned'}, status=403)

    settings_obj, _ = ParkingSettings.objects.get_or_create(parking=parking)

    if request.method == 'GET':
        return Response(ParkingSettingsSerializer(settings_obj).data)

    if request.method in ('POST', 'PUT'):
        serializer = ParkingSettingsSerializer(settings_obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)


# ===== АБОНЕМЕНТЫ =====

@csrf_exempt
@login_required
def abonement_api(request):
    parking = get_parking_for_user(request.user)
    if not parking:
        return JsonResponse({'error': 'No parking assigned'}, status=403)

    if request.method == 'GET':
        qs = Abonement.objects.filter(parking=parking)
        tarif = request.GET.get('tarif')
        if tarif:
            qs = qs.filter(tarif_type=tarif)
        data = AbonementSerializer(qs, many=True).data
        return JsonResponse(list(data), safe=False)

    if request.method == 'POST':
        body = json.loads(request.body)
        body['parking'] = parking.id
        body.pop('end_date', None)
        body.pop('summa', None)
        serializer = AbonementSerializer(data=body)
        if serializer.is_valid():
            serializer.save()
            return JsonResponse(serializer.data, status=201)
        return JsonResponse(serializer.errors, status=400)

    return JsonResponse({'error': 'Method not allowed'}, status=405)


@csrf_exempt
@login_required
def abonement_detail_api(request, pk):
    parking = get_parking_for_user(request.user)
    if not parking:
        return JsonResponse({'error': 'No parking assigned'}, status=403)

    try:
        ab = Abonement.objects.get(pk=pk, parking=parking)
    except Abonement.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    if request.method == 'GET':
        return JsonResponse(AbonementSerializer(ab).data)

    if request.method == 'PUT':
        body = json.loads(request.body)
        body['parking'] = parking.id
        body.pop('end_date', None)
        body.pop('summa', None)
        serializer = AbonementSerializer(ab, data=body, partial=True)
        if serializer.is_valid():
            ab.end_date = None
            ab.summa = None
            serializer.save()
            return JsonResponse(AbonementSerializer(ab).data)
        return JsonResponse(serializer.errors, status=400)

    if request.method == 'DELETE':
        ab.delete()
        return JsonResponse({'ok': True})

    return JsonResponse({'error': 'Method not allowed'}, status=405)


@api_view(['GET'])
@login_required
def abonement_expiring_api(request):
    parking = get_parking_for_user(request.user)
    if not parking:
        return Response({'error': 'No parking assigned'}, status=403)

    today = timezone.now().date()
    in_7 = today + timedelta(days=7)
    qs = Abonement.objects.filter(parking=parking, end_date__gte=today, end_date__lte=in_7)
    data = AbonementSerializer(qs, many=True).data
    return Response(list(data))


@csrf_exempt
@login_required
def abonement_sms_send(request, pk):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    parking = get_parking_for_user(request.user)
    if not parking:
        return JsonResponse({'error': 'No parking assigned'}, status=403)

    try:
        ab = Abonement.objects.get(pk=pk, parking=parking)
    except Abonement.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    days_left = (ab.end_date - timezone.now().date()).days
    message = (
        f"Hurmatli mijoz! Sizning {ab.nomer} raqamli avtomobilingiz uchun "
        f"to'lovli to'xtash joyi abonamenti {days_left} kun ichida tugaydi "
        f"({ab.end_date.strftime('%d.%m.%Y')}). "
        f"Iltimos, yangilang."
    )

    log = SmsLog.objects.create(
        abonement=ab,
        phone=ab.telefon,
        message=message,
        status=SmsLog.STATUS_PENDING,
    )

    # Провайдер не подключён — помечаем как ожидающий
    # Когда подключите провайдера, здесь вызовите его API и обновите log.status
    log.status = SmsLog.STATUS_PENDING
    log.save()

    return JsonResponse({
        'ok': True,
        'message': message,
        'phone': ab.telefon,
        'status': 'pending',
        'note': 'SMS провайдер не подключён. Сообщение сохранено в логах.'
    })


@login_required
def abonement_page(request):
    if not is_owner(request.user):
        return HttpResponseRedirect('/dashboard/')
    return render(request, 'dashboard/abonement.html', {'user': request.user})


@login_required
def download_chrome_shortcut(request):
    """Скачивает .bat файл, который создаёт ярлык Chrome --kiosk-printing на рабочем столе."""
    site_url = request.build_absolute_uri('/').rstrip('/')
    lines = [
        '@echo off',
        'chcp 1251 > nul',
        'powershell -NoProfile -Command "'
        '$s = (New-Object -COM WScript.Shell).CreateShortcut('
        '[Environment]::GetFolderPath(\'Desktop\') + \'\\Avtoparking POS.lnk\');'
        '$s.TargetPath = \'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe\';'
        f'$s.Arguments = \'--kiosk-printing {site_url}/owner-dashboard/\';'
        '$s.IconLocation = \'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe,0\';'
        '$s.Save()"',
        'echo.',
        'echo Yarlik muvaffaqiyatli yaratildi! / Yarlik muvaffaqiyatli yaratildi!',
        'pause',
    ]
    bat_bytes = '\r\n'.join(lines).encode('cp1251')
    response = HttpResponse(bat_bytes, content_type='application/octet-stream')
    response['Content-Disposition'] = 'attachment; filename="create_pos_shortcut.bat"'
    return response


# ===== PARKING INTEGRATIONS CRUD =====

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def parking_integration_list_api(request):
    if not request.user.is_superuser:
        return Response({'error': 'Forbidden'}, status=403)
    parking_id = request.GET.get('parking') or request.data.get('parking')
    if request.method == 'GET':
        qs = ParkingIntegration.objects.filter(parking_id=parking_id) if parking_id else ParkingIntegration.objects.all()
        return Response(ParkingIntegrationSerializer(qs, many=True).data)
    serializer = ParkingIntegrationSerializer(data=request.data)
    if serializer.is_valid():
        return Response(ParkingIntegrationSerializer(serializer.save()).data, status=201)
    return Response(serializer.errors, status=400)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def parking_integration_detail_api(request, pk):
    if not request.user.is_superuser:
        return Response({'error': 'Forbidden'}, status=403)
    try:
        obj = ParkingIntegration.objects.get(pk=pk)
    except ParkingIntegration.DoesNotExist:
        return Response({'error': 'Not found'}, status=404)
    if request.method == 'DELETE':
        obj.delete()
        return Response(status=204)
    serializer = ParkingIntegrationSerializer(obj, data=request.data, partial=(request.method == 'PATCH'))
    if serializer.is_valid():
        return Response(ParkingIntegrationSerializer(serializer.save()).data)
    return Response(serializer.errors, status=400)


# ===== INTEGRATION TEST PROXY =====

@login_required
def integration_test_page(request, parking_id):
    if not request.user.is_superuser:
        return HttpResponseRedirect('/dashboard/')
    try:
        parking = Parking.objects.get(pk=parking_id)
    except Parking.DoesNotExist:
        return HttpResponseRedirect('/dashboard/')
    integrations = list(parking.integrations.values('id', 'type', 'login', 'password', 'config', 'is_active'))
    return render(request, 'dashboard/integration_test.html', {
        'parking': parking,
        'integrations_json': json.dumps(integrations),
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def integration_proxy_api(request):
    """Proxies HTTP requests to external APIs (SmartPOS etc.) for testing."""
    if not request.user.is_superuser:
        return Response({'error': 'Forbidden'}, status=403)

    url = request.data.get('url', '').strip()
    method = request.data.get('method', 'GET').upper()
    req_headers = {str(k): str(v) for k, v in (request.data.get('headers') or {}).items()}
    body = request.data.get('body')

    if not url:
        return Response({'error': 'URL обязателен'}, status=400)
    if not url.startswith('http'):
        return Response({'error': 'URL должен начинаться с http:// или https://'}, status=400)

    import time as _time
    import urllib.request as _urllib_req
    import urllib.error as _urllib_err

    payload = None
    if body is not None:
        payload = json.dumps(body).encode('utf-8') if isinstance(body, (dict, list)) else str(body).encode('utf-8')

    status = 0
    raw = ''
    resp_headers = {}
    elapsed = 0
    network_error = None

    try:
        req = _urllib_req.Request(url, data=payload, headers=req_headers, method=method)
        t0 = _time.monotonic()
        with _urllib_req.urlopen(req, timeout=30) as resp:
            elapsed = round((_time.monotonic() - t0) * 1000)
            raw = resp.read().decode('utf-8', errors='replace')
            resp_headers = dict(resp.headers)
            status = resp.status
    except _urllib_err.HTTPError as e:
        elapsed = 0
        raw = e.read().decode('utf-8', errors='replace')
        resp_headers = dict(e.headers)
        status = e.code
    except Exception as e:
        network_error = str(e)

    if network_error:
        return Response({'status': 0, 'body': None, 'body_raw': '', 'headers': {}, 'elapsed': 0, 'error': network_error})

    try:
        parsed = json.loads(raw)
    except Exception:
        parsed = None

    return Response({'status': status, 'headers': resp_headers, 'body': parsed, 'body_raw': raw, 'elapsed': elapsed})


# ===== GLOBAL VIP NUMBERS =====

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def global_vip_list_api(request):
    if not is_regional_user(request.user):
        return Response({'error': 'Forbidden'}, status=403)
    if request.method == 'GET':
        qs = GlobalVIPNomer.objects.all().order_by('-created')
        return Response(GlobalVIPNomerSerializer(qs, many=True).data)
    serializer = GlobalVIPNomerSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        from django.core.cache import cache
        cache.delete('global_vip_patterns')
        return Response(GlobalVIPNomerSerializer(obj).data, status=201)
    return Response(serializer.errors, status=400)


@api_view(['PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def global_vip_detail_api(request, pk):
    if not is_regional_user(request.user):
        return Response({'error': 'Forbidden'}, status=403)
    try:
        obj = GlobalVIPNomer.objects.get(pk=pk)
    except GlobalVIPNomer.DoesNotExist:
        return Response({'error': 'Not found'}, status=404)
    if request.method == 'DELETE':
        obj.delete()
        from django.core.cache import cache
        cache.delete('global_vip_patterns')
        return Response(status=204)
    serializer = GlobalVIPNomerSerializer(obj, data=request.data, partial=(request.method == 'PATCH'))
    if serializer.is_valid():
        serializer.save()
        from django.core.cache import cache
        cache.delete('global_vip_patterns')
        return Response(serializer.data)
    return Response(serializer.errors, status=400)


