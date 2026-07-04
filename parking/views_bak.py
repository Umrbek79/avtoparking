import logging
import os
import uuid
from datetime import datetime
from xml.etree.ElementTree import XMLParser, ParseError

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from rest_framework.decorators import api_view, permission_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView

from jarima_maydon import settings
from .models import *
from .serializers import *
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





# CRUD для JarimaMaydon
@api_view(['GET'])
@permission_classes([AllowAny])
def list_jarima_maydon(request):
    items = JarimaMaydon.objects.all()
    serializer = JarimaMaydonSerializer(items, many=True)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([AllowAny])
def create_jarima_maydon(request):
    serializer = JarimaMaydonSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([AllowAny])
def retrieve_jarima_maydon(request, pk):
    try:
        item = JarimaMaydon.objects.get(pk=pk)
    except JarimaMaydon.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    serializer = JarimaMaydonSerializer(item)
    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([AllowAny])
def update_jarima_maydon(request, pk):
    try:
        item = JarimaMaydon.objects.get(pk=pk)
    except JarimaMaydon.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    serializer = JarimaMaydonSerializer(item, data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
@permission_classes([AllowAny])
def delete_jarima_maydon(request, pk):
    try:
        item = JarimaMaydon.objects.get(pk=pk)
    except JarimaMaydon.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    item.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)

# Аналогичные представления создайте для остальных моделей (Avto, AvtoKirish, AvtoChiqish, Oplata)

@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
@csrf_exempt
def jarima_maydon_list_create(request):
    if request.method == 'GET':
        items = JarimaMaydon.objects.all()
        serializer = JarimaMaydonSerializer(items, many=True)
        return Response(serializer.data)

    if request.method == 'POST':
        print(request.data)
        serializer = JarimaMaydonSerializer(data=request.data)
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
        item = JarimaMaydon.objects.get(pk=pk)
    except JarimaMaydon.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'PUT':
        serializer = JarimaMaydonSerializer(item, data=request.data)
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
            # Определяем куда редиректить
            from .views import is_owner
            redirect_url = '/owner-dashboard/' if is_owner(user) else '/dashboard/'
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


def save_image(image_file, original_filename):
    # Create ANPR images directory if it doesn't exist
    upload_dir = os.path.join(settings.MEDIA_ROOT, 'anpr_images')
    os.makedirs(upload_dir, exist_ok=True)

    # Generate unique filename with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    unique_id = str(uuid.uuid4())[:8]
    file_ext = os.path.splitext(original_filename)[1]
    new_filename = f'anpr_{timestamp}_{unique_id}{file_ext}'

    # Save the file
    file_path = os.path.join(upload_dir, new_filename)
    with open(file_path, 'wb+') as destination:
        for chunk in image_file.chunks():
            destination.write(chunk)

    # Return relative path from MEDIA_ROOT
    return os.path.join('anpr_images', new_filename)


class ANPRDataView(APIView):
    parser_classes = (MultiPartParser, FormParser, XMLParser)
    authentication_classes = []
    permission_classes = []

    @csrf_exempt
    def post(self, request, *args, **kwargs):
        try:
            anpr_data = {}
            saved_images = []

            # Handle direct XML data or form data
            if request.content_type == 'application/xml':
                xml_data = request.data
            elif 'xml_data' in request.data:
                xml_data = request.data['xml_data']
            else:
                raise ParseError('No XML data found in request')

            root = ET.fromstring(xml_data)

            # Extract namespace if present
            ns = {'ns': root.tag.split('}')[0].strip('{') if '}' in root.tag else ''}

            # Extract relevant data
            anpr_data.update({
                'ip_address': root.find('.//ns:ipAddress', ns).text if root.find('.//ns:ipAddress',
                                                                                 ns) is not None else None,
                'date_time': root.find('.//ns:dateTime', ns).text if root.find('.//ns:dateTime',
                                                                               ns) is not None else None,
                'event_type': root.find('.//ns:eventType', ns).text if root.find('.//ns:eventType',
                                                                                 ns) is not None else None,
                'device_id': root.find('.//ns:deviceID', ns).text if root.find('.//ns:deviceID',
                                                                               ns) is not None else None,
                'mac_address': root.find('.//ns:macAddress', ns).text if root.find('.//ns:macAddress',
                                                                                   ns) is not None else None,
                'device_uuid': root.find('.//ns:deviceUUID', ns).text if root.find('.//ns:deviceUUID',
                                                                                   ns) is not None else None,
                'serial': root.find('.//ns:deviceUUID', ns).text[-9:] if root.find('.//ns:deviceUUID',
                                                                                   ns) is not None else None,
            })

            # Extract ANPR specific data
            anpr_element = root.find('.//ns:ANPR', ns)
            if anpr_element is not None:
                anpr_data.update({
                    'license_plate': anpr_element.find('.//ns:licensePlate', ns).text if anpr_element.find(
                        './/ns:licensePlate', ns) is not None else None,
                    'confidence_level': anpr_element.find('.//ns:confidenceLevel', ns).text if anpr_element.find(
                        './/ns:confidenceLevel', ns) is not None else None,
                    'vehicle_type': anpr_element.find('.//ns:vehicleType', ns).text if anpr_element.find(
                        './/ns:vehicleType', ns) is not None else None,
                })

            # Handle image files
            for field_name, file_obj in request.FILES.items():
                if file_obj.content_type.startswith('image/'):
                    saved_path = save_image(file_obj, file_obj.name)
                    saved_images.append({
                        'original_name': file_obj.name,
                        'saved_path': saved_path,
                        'content_type': file_obj.content_type,
                        'size': file_obj.size
                    })

            # Add saved images to response data
            anpr_data['saved_images'] = saved_images

            print(anpr_data)
            logger.info(anpr_data)

            return Response({
                'status': 'success',
                'data': anpr_data
            }, status=status.HTTP_200_OK)

        except ET.ParseError as e:
            logger.error(str(e))
            return Response({
                'status': 'error',
                'message': 'Invalid XML format',
                'detail': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(str(e))
            return Response({
                'status': 'error',
                'message': 'Failed to process request',
                'detail': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@login_required
def devices_list(request, maydon_id=None):
    """Get all devices with their associated jarima maydon information."""
    if maydon_id:
        devices = Devices.objects.filter(jarimamaydon_id=maydon_id)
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
    maydon = get_object_or_404(JarimaMaydon, pk=maydon_id)
    devices = Devices.objects.filter(jarimamaydon=maydon)
    context = {
        'maydon': maydon,
        'devices': devices
    }
    return render(request, 'device_list_page.html', context)

@login_required
def root_view(request):
    """Root view that redirects users based on their role."""
    if is_owner(request.user):
        # Если пользователь владелец штрафплощадки, перенаправляем на его дашбоард
        return HttpResponseRedirect('/owner-dashboard/')
    elif request.user.is_staff or request.user.is_superuser:
        # Если пользователь админ, перенаправляем на админский дашбоард
        return HttpResponseRedirect('/dashboard/')
    else:
        # Если обычный пользователь, перенаправляем на страницу входа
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
    maydon = get_object_or_404(JarimaMaydon, pk=maydon_id)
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
            jarimamaydon = validated_data.get('jarimamaydon')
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
    GET: ?jarimamaydon=<id> - список тарифов для штрафплощадки
    POST: создать тариф
    """
    jarimamaydon_id = request.GET.get('jarimamaydon')
    if request.method == 'GET':
        if jarimamaydon_id and jarimamaydon_id != 'undefined':
            try:
                # Validate that jarimamaydon_id is a valid integer
                jarimamaydon_id = int(jarimamaydon_id)
                tarifs = Tarif.objects.filter(jarimamaydon_id=jarimamaydon_id)
            except (ValueError, TypeError):
                # If jarimamaydon_id is not a valid integer, return empty list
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
            response = requests.post(url, data=json.dumps(msg), headers=headers, verify=False).json()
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
            response = requests.post(url, data=json.dumps(msg), headers=headers, verify=False).json()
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
        response = requests.post(url, data=json.dumps(msg), headers=headers, verify=False).json()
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
                    response = requests.post(url, data=json.dumps(msg), headers=headers, verify=False).json()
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
    response = requests.post(url, data=json.dumps(msg), headers=headers, verify=False).json()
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
        response = requests.put(url, data=xml_data, headers=headers, verify=False)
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
    maydon = JarimaMaydon.objects.filter(user=request.user).first()
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    data = {
        'id': maydon.id,
        'nomi': maydon.nomi,
        'adres': maydon.adres,
        'telefon': maydon.telefon,
        'direktor': maydon.direktor,
        'isactive': maydon.isactive,
        'primech': maydon.primech,
    }
    return Response(data)

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def my_avtos(request):
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    
    maydon = JarimaMaydon.objects.filter(user=request.user).first()
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    
    if request.method == 'GET':
        avtos = Avto.objects.filter(jarimamaydon=maydon)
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
                tarif = Tarif.objects.filter(jarimamaydon=maydon).first()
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
        data['jarimamaydon'] = maydon.id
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
    maydon = JarimaMaydon.objects.filter(user=request.user).first()
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    try:
        avto = Avto.objects.get(pk=pk, jarimamaydon=maydon)
    except Avto.DoesNotExist:
        return Response({'detail': 'Not found'}, status=404)
    if request.method == 'PUT':
        data = request.data.copy()
        data['jarimamaydon'] = maydon.id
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
    maydon = JarimaMaydon.objects.filter(user=request.user).first()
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
    
    chiqish_qs = AvtoChiqish.objects.filter(avto__jarimamaydon=maydon)
    chiqish_qs = chiqish_qs.filter(chiqish__date__gte=start)
    chiqish_qs = chiqish_qs.filter(chiqish__date__lte=end)
    result = []
    for chiqish in chiqish_qs.select_related('avto'):
        avto = chiqish.avto
        tarif = Tarif.objects.filter(jarimamaydon=maydon).first()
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
    maydon = JarimaMaydon.objects.filter(user=request.user).first()
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    avto_id = request.data.get('avto_id')
    summa = request.data.get('summa')
    primech = request.data.get('primech', '')
    if not avto_id or not summa:
        return Response({'detail': 'avto_id and summa required'}, status=400)
    try:
        avto = Avto.objects.get(pk=avto_id, jarimamaydon=maydon)
    except Avto.DoesNotExist:
        return Response({'detail': 'Avto not found'}, status=404)
    oplata = Oplata.objects.create(jarimamaydon=maydon, avto=avto, summa=summa, ostatok=0, primech=primech)
    return Response({'id': oplata.id, 'summa': oplata.summa, 'primech': oplata.primech}, status=201)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def oplata_history_api(request):
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    maydon = JarimaMaydon.objects.filter(user=request.user).first()
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    avto_id = request.GET.get('avto_id')
    if not avto_id:
        return Response({'detail': 'avto_id required'}, status=400)
    oplatas = Oplata.objects.filter(jarimamaydon=maydon, avto_id=avto_id)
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
    maydon = JarimaMaydon.objects.filter(user=request.user).first()
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    oplatas = Oplata.objects.filter(jarimamaydon=maydon)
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
        polzovatels = Polzovatel.objects.select_related('user', 'jarimamaydon').all()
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
                'jarimamaydon': data.get('jarimamaydon'),
                'parol': data.get('parol'),
                'isactive': data.get('isactive', True)
            }
            
            serializer = PolzovatelSerializer(data=polzovatel_data)
            if serializer.is_valid():
                polzovatel = serializer.save()
                
                # Управляем группами пользователя
                has_maydon = polzovatel.jarimamaydon is not None
                manage_user_groups(user, has_maydon)
                
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            else:
                # Если не удалось создать Polzovatel, удаляем пользователя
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
            polzovatel_data = {
                'user': user.id,
                'login': data.get('login'),
                'jarimamaydon': data.get('jarimamaydon'),
                'parol': data.get('parol'),
                'isactive': data.get('isactive', polzovatel.isactive)
            }
            
            serializer = PolzovatelSerializer(polzovatel, data=polzovatel_data)
            if serializer.is_valid():
                updated_polzovatel = serializer.save()
                
                # Управляем группами пользователя
                has_maydon = updated_polzovatel.jarimamaydon is not None
                manage_user_groups(user, has_maydon)
                
                return Response(serializer.data)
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
    
    maydon = JarimaMaydon.objects.filter(user=request.user).first()
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    
    avto_id = request.data.get('avto_id')
    ruxsat_fio = request.data.get('ruxsat_fio', '')
    primech = request.data.get('primech', '')
    
    if not avto_id:
        return Response({'detail': 'avto_id required'}, status=400)
    
    try:
        avto = Avto.objects.get(pk=avto_id, jarimamaydon=maydon)
    except Avto.DoesNotExist:
        return Response({'detail': 'Avto not found'}, status=404)
    
    # Проверяем, не вышел ли уже автомобиль
    if AvtoChiqish.objects.filter(avto=avto).exists():
        return Response({'detail': 'Avto already exited'}, status=400)
    
    # Получаем тариф
    tarif = Tarif.objects.filter(jarimamaydon=maydon).first()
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
        jarimamaydon=maydon,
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
    
    maydon = JarimaMaydon.objects.filter(user=request.user).first()
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    
    try:
        avto = Avto.objects.get(pk=avto_id, jarimamaydon=maydon)
    except Avto.DoesNotExist:
        return Response({'detail': 'Avto not found'}, status=404)
    
    # Проверяем, не вышел ли уже автомобиль
    if AvtoChiqish.objects.filter(avto=avto).exists():
        return Response({'detail': 'Avto already exited'}, status=400)
    
    # Получаем тариф
    tarif = Tarif.objects.filter(jarimamaydon=maydon).first()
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
    
    maydon = JarimaMaydon.objects.filter(user=request.user).first()
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    
    start = request.GET.get('start')
    end = request.GET.get('end')
    
    ruxsats = Ruxsat.objects.filter(jarimamaydon=maydon).select_related('avto')
    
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
        tarif = Tarif.objects.filter(jarimamaydon=maydon).first()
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


# === CAMERA API VIEWS ===

@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def camera_entry_api(request):
    """
    API для регистрации въезда автомобиля (камера на въезде)
    """
    try:
        serializer = CameraEntrySerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'status': 'error',
                'message': 'Ошибка валидации данных',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        validated_data = serializer.validated_data
        device_serial = validated_data['device_serial']
        license_plate = validated_data['license_plate']
        entry_timestamp = validated_data['timestamp']
        image_path = validated_data.get('image_path')
        notes = validated_data.get('notes', '')
        
        # Получаем устройство
        try:
            device = Devices.objects.get(serial=device_serial)
            jarimamaydon = device.jarimamaydon
        except Devices.DoesNotExist:
            return Response({
                'status': 'error',
                'message': f'Устройство с серийным номером {device_serial} не найдено'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Проверяем, нет ли уже активной сессии для этого номера
        existing_session = ParkingSession.objects.filter(
            nomer=license_plate,
            jarimamaydon=jarimamaydon,
            status='ACTIVE'
        ).first()
        
        if existing_session:
            return Response({
                'status': 'warning',
                'message': f'Автомобиль {license_plate} уже находится на штрафстоянке',
                'session_id': existing_session.id,
                'entry_time': existing_session.entry_time,
                'days': existing_session.calculate_days()
            }, status=status.HTTP_200_OK)
        
        # Создаем новую сессию
        parking_session = ParkingSession.objects.create(
            jarimamaydon=jarimamaydon,
            nomer=license_plate,
            entry_time=entry_timestamp,
            entry_device=device,
            entry_image_path=image_path,
            notes=notes
        )
        
        logger.info(f'Registered entry: {license_plate} at {jarimamaydon.nomi} '
                   f'via device {device_serial} at {entry_timestamp}')
        
        return Response({
            'status': 'success',
            'message': f'Въезд автомобиля {license_plate} зарегистрирован',
            'session_id': parking_session.id,
            'entry_time': parking_session.entry_time,
            'jarimamaydon': jarimamaydon.nomi,
            'device_serial': device_serial
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        logger.error(f'Camera entry error: {str(e)}')
        return Response({
            'status': 'error',
            'message': 'Внутренняя ошибка сервера',
            'detail': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def camera_exit_api(request):
    """
    API для регистрации выезда автомобиля (камера на выезде)
    """
    try:
        serializer = CameraExitSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'status': 'error',
                'message': 'Ошибка валидации данных',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        validated_data = serializer.validated_data
        device_serial = validated_data['device_serial']
        license_plate = validated_data['license_plate']
        exit_timestamp = validated_data['timestamp']
        image_path = validated_data.get('image_path')
        notes = validated_data.get('notes', '')
        
        # Получаем устройство
        try:
            device = Devices.objects.get(serial=device_serial)
            jarimamaydon = device.jarimamaydon
        except Devices.DoesNotExist:
            return Response({
                'status': 'error',
                'message': f'Устройство с серийным номером {device_serial} не найдено'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Ищем активную сессию для этого номера
        active_session = ParkingSession.objects.filter(
            nomer=license_plate,
            jarimamaydon=jarimamaydon,
            status='ACTIVE'
        ).first()
        
        if not active_session:
            return Response({
                'status': 'warning',
                'message': f'Активная сессия для автомобиля {license_plate} не найдена',
                'detail': 'Возможно, автомобиль уже выехал или не был зарегистрирован'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Обновляем сессию - регистрируем выезд
        active_session.exit_time = exit_timestamp
        active_session.exit_device = device
        active_session.exit_image_path = image_path
        active_session.status = 'EXITED'
        
        # Добавляем заметки от камеры к существующим
        if notes:
            existing_notes = active_session.notes or ''
            active_session.notes = f"{existing_notes}\n{notes}".strip()
        
        active_session.save()  # Сумма рассчитается автоматически в save()
        
        # Рассчитываем финальные данные
        days = active_session.calculate_days()
        total_amount = active_session.calculated_amount or 0
        
        logger.info(f'Registered exit: {license_plate} from {jarimamaydon.nomi} '
                   f'via device {device_serial} at {exit_timestamp}. '
                   f'Total days: {days}, Amount: {total_amount}')
        
        return Response({
            'status': 'success',
            'message': f'Выезд автомобиля {license_plate} зарегистрирован',
            'session_id': active_session.id,
            'entry_time': active_session.entry_time,
            'exit_time': active_session.exit_time,
            'days': days,
            'calculated_amount': total_amount,
            'jarimamaydon': jarimamaydon.nomi,
            'device_serial': device_serial
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f'Camera exit error: {str(e)}')
        return Response({
            'status': 'error',
            'message': 'Внутренняя ошибка сервера',
            'detail': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def parking_sessions_api(request):
    """
    API для получения списка сессий пребывания (только для владельцев штрафстоянок)
    """
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    
    maydon = JarimaMaydon.objects.filter(user=request.user).first()
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    
    # Фильтры
    status_filter = request.GET.get('status')  # 'ACTIVE' или 'EXITED'
    start_date = request.GET.get('start')
    end_date = request.GET.get('end')
    license_plate = request.GET.get('nomer')
    
    sessions = ParkingSession.objects.filter(jarimamaydon=maydon)
    
    if status_filter:
        sessions = sessions.filter(status=status_filter)
    
    if start_date:
        sessions = sessions.filter(entry_time__date__gte=parse_date(start_date))
    
    if end_date:
        sessions = sessions.filter(entry_time__date__lte=parse_date(end_date))
    
    if license_plate:
        sessions = sessions.filter(nomer__icontains=license_plate)
    
    sessions = sessions.order_by('-entry_time')
    
    serializer = ParkingSessionSerializer(sessions, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def parking_session_detail_api(request, session_id):
    """
    API для получения детальной информации о конкретной сессии
    """
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    
    maydon = JarimaMaydon.objects.filter(user=request.user).first()
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    
    try:
        session = ParkingSession.objects.get(id=session_id, jarimamaydon=maydon)
    except ParkingSession.DoesNotExist:
        return Response({'detail': 'Session not found'}, status=404)
    
    serializer = ParkingSessionSerializer(session)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def parking_sessions_export_excel(request):
    """
    API для экспорта сессий в Excel
    """
    if not is_owner(request.user):
        return Response({'detail': 'Forbidden'}, status=403)
    
    maydon = JarimaMaydon.objects.filter(user=request.user).first()
    if not maydon:
        return Response({'detail': 'No maydon found'}, status=404)
    
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, PatternFill
        from django.http import HttpResponse
        import io
        
        # Фильтры аналогично parking_sessions_api
        status_filter = request.GET.get('status')
        start_date = request.GET.get('start')
        end_date = request.GET.get('end')
        license_plate = request.GET.get('nomer')
        
        sessions = ParkingSession.objects.filter(jarimamaydon=maydon)
        
        if status_filter:
            sessions = sessions.filter(status=status_filter)
        if start_date:
            sessions = sessions.filter(entry_time__date__gte=parse_date(start_date))
        if end_date:
            sessions = sessions.filter(entry_time__date__lte=parse_date(end_date))
        if license_plate:
            sessions = sessions.filter(nomer__icontains=license_plate)
        
        sessions = sessions.order_by('-entry_time')
        
        # Создаем Excel файл
        wb = Workbook()
        ws = wb.active
        ws.title = "Сессии парковки"
        
        # Заголовки
        headers = [
            'Номер авто', 'Статус', 'Время въезда', 'Время выезда', 
            'Дней', 'Сумма', 'Устройство въезда', 'Устройство выезда', 'Примечания'
        ]
        
        # Стили заголовков
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_alignment = Alignment(horizontal="center")
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
        
        # Данные
        for row, session in enumerate(sessions, 2):
            ws.cell(row=row, column=1, value=session.nomer)
            ws.cell(row=row, column=2, value=session.get_status_display())
            ws.cell(row=row, column=3, value=session.entry_time.strftime('%d.%m.%Y %H:%M') if session.entry_time else '')
            ws.cell(row=row, column=4, value=session.exit_time.strftime('%d.%m.%Y %H:%M') if session.exit_time else '')
            ws.cell(row=row, column=5, value=session.calculate_days())
            ws.cell(row=row, column=6, value=float(session.calculated_amount or session.calculate_amount()))
            ws.cell(row=row, column=7, value=session.entry_device.serial if session.entry_device else '')
            ws.cell(row=row, column=8, value=session.exit_device.serial if session.exit_device else '')
            ws.cell(row=row, column=9, value=session.notes or '')
        
        # Автоширина столбцов
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
        
        # Создаем HTTP response с Excel файлом
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)
        
        response = HttpResponse(
            output.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
        filename = f"parking_sessions_{maydon.nomi}_{timezone.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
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

