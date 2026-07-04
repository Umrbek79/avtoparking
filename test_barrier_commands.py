"""
Тестовые команды для открытия шлагбаума через Hikvision ISAPI (локально).

Камера должна быть доступна в локальной сети.
Аутентификация: Digest Auth (Hikvision использует Digest, не Basic).

Запуск: python test_barrier_commands.py
"""

import requests
from requests.auth import HTTPDigestAuth
import xml.etree.ElementTree as ET
import json

# ============================================================
# НАСТРОЙКИ — ЗАПОЛНИТЬ ПЕРЕД ЗАПУСКОМ
# ============================================================
CAMERA_IP   = "192.168.1.100"   # IP-адрес камеры
CAMERA_PORT = 80                 # Порт (обычно 80 или 8000)
USERNAME    = "admin"            # Логин
PASSWORD    = "12345"            # Пароль
ALARM_OUTPUT_ID = 1              # Номер релейного выхода (обычно 1)
# ============================================================

BASE_URL = f"http://{CAMERA_IP}:{CAMERA_PORT}"
AUTH = HTTPDigestAuth(USERNAME, PASSWORD)
HEADERS_XML = {"Content-Type": "application/xml"}


def print_result(label, response):
    print(f"\n{'='*60}")
    print(f"  {label}")
    print(f"  URL: {response.url}")
    print(f"  HTTP статус: {response.status_code}")
    print(f"  Ответ:\n{response.text[:1000]}")
    print(f"{'='*60}")


# ============================================================
# ШАГ 1: Проверка доступности камеры — информация об устройстве
# ============================================================
def step1_device_info():
    url = f"{BASE_URL}/ISAPI/System/deviceInfo"
    try:
        r = requests.get(url, auth=AUTH, timeout=5)
        print_result("ШАГ 1: Информация об устройстве (GET /ISAPI/System/deviceInfo)", r)
    except Exception as e:
        print(f"\n[ОШИБКА] ШАГ 1: {e}")


# ============================================================
# ШАГ 2: Список доступных выходов тревоги (реле)
# ============================================================
def step2_list_alarm_outputs():
    url = f"{BASE_URL}/ISAPI/alarm/IO/outputs"
    try:
        r = requests.get(url, auth=AUTH, timeout=5)
        print_result("ШАГ 2: Список реле/выходов (GET /ISAPI/alarm/IO/outputs)", r)
    except Exception as e:
        print(f"\n[ОШИБКА] ШАГ 2: {e}")


# ============================================================
# ШАГ 3: Статус конкретного выхода
# ============================================================
def step3_output_status():
    url = f"{BASE_URL}/ISAPI/alarm/IO/outputs/{ALARM_OUTPUT_ID}"
    try:
        r = requests.get(url, auth=AUTH, timeout=5)
        print_result(f"ШАГ 3: Статус реле #{ALARM_OUTPUT_ID} (GET /ISAPI/alarm/IO/outputs/{ALARM_OUTPUT_ID})", r)
    except Exception as e:
        print(f"\n[ОШИБКА] ШАГ 3: {e}")


# ============================================================
# ШАГ 4: ОТКРЫТЬ ШЛАГБАУМ — активировать реле (PUT trigger)
# Это основная команда для открытия
# ============================================================
def step4_trigger_barrier():
    url = f"{BASE_URL}/ISAPI/alarm/IO/outputs/{ALARM_OUTPUT_ID}/trigger"
    # Некоторые камеры принимают пустое тело, некоторые требуют XML
    xml_body = f"""<?xml version="1.0" encoding="UTF-8"?>
<IOPortData version="2.0" xmlns="http://www.isapi.org/ver20/XMLSchema">
    <outputState>active</outputState>
</IOPortData>"""
    try:
        r = requests.put(url, auth=AUTH, headers=HEADERS_XML, data=xml_body, timeout=5)
        print_result(f"ШАГ 4: ОТКРЫТЬ ШЛАГБАУМ (PUT /ISAPI/alarm/IO/outputs/{ALARM_OUTPUT_ID}/trigger)", r)
    except Exception as e:
        print(f"\n[ОШИБКА] ШАГ 4: {e}")


# ============================================================
# ШАГ 4b: Альтернатива — через SDK CGI (старые камеры)
# ============================================================
def step4b_cgi_trigger():
    url = f"{BASE_URL}/ISAPI/System/IO/outputs/{ALARM_OUTPUT_ID}/trigger"
    try:
        r = requests.put(url, auth=AUTH, timeout=5)
        print_result(f"ШАГ 4b: ОТКРЫТЬ (PUT /ISAPI/System/IO/outputs/{ALARM_OUTPUT_ID}/trigger)", r)
    except Exception as e:
        print(f"\n[ОШИБКА] ШАГ 4b: {e}")


# ============================================================
# ШАГ 5: Альтернатива через старый CGI интерфейс
# ============================================================
def step5_legacy_cgi():
    # Для старых прошивок DS-2CD серии
    url = f"{BASE_URL}/cgi-bin/io.cgi"
    params = {"action": "trigger", "channel": ALARM_OUTPUT_ID}
    try:
        r = requests.get(url, auth=AUTH, params=params, timeout=5)
        print_result("ШАГ 5: CGI-триггер (GET /cgi-bin/io.cgi?action=trigger&channel=X)", r)
    except Exception as e:
        print(f"\n[ОШИБКА] ШАГ 5: {e}")


# ============================================================
# ШАГ 6: Открыть дверь через access control ISAPI
# (DS-K1T, DS-K2, DS-K3 и другие контроллеры доступа)
# ============================================================
def step6_access_control_open():
    url = f"{BASE_URL}/ISAPI/AccessControl/RemoteControl/door/{ALARM_OUTPUT_ID}"
    xml_body = f"""<?xml version="1.0" encoding="UTF-8"?>
<RemoteControlDoor version="2.0" xmlns="http://www.isapi.org/ver20/XMLSchema">
    <cmd>open</cmd>
</RemoteControlDoor>"""
    try:
        r = requests.put(url, auth=AUTH, headers=HEADERS_XML, data=xml_body, timeout=5)
        print_result(f"ШАГ 6: Access Control open door (PUT /ISAPI/AccessControl/RemoteControl/door/{ALARM_OUTPUT_ID})", r)
    except Exception as e:
        print(f"\n[ОШИБКА] ШАГ 6: {e}")


# ============================================================
# ШАГ 7: Проверить возможности камеры (capabilities)
# ============================================================
def step7_capabilities():
    url = f"{BASE_URL}/ISAPI/System/capabilities"
    try:
        r = requests.get(url, auth=AUTH, timeout=5)
        print_result("ШАГ 7: Capabilities (GET /ISAPI/System/capabilities)", r)
    except Exception as e:
        print(f"\n[ОШИБКА] ШАГ 7: {e}")


# ============================================================
# ЗАПУСК
# ============================================================
if __name__ == "__main__":
    print(f"\nТестирование камеры: {BASE_URL}")
    print(f"Логин: {USERNAME} / Пароль: {PASSWORD}")
    print(f"Выход тревоги (реле): #{ALARM_OUTPUT_ID}\n")

    # Последовательно выполняем шаги
    step1_device_info()
    step2_list_alarm_outputs()
    step3_output_status()
    step4_trigger_barrier()      # <-- основная команда
    step4b_cgi_trigger()         # <-- альтернатива
    step5_legacy_cgi()           # <-- старые прошивки
    step6_access_control_open()  # <-- если контроллер доступа
    step7_capabilities()

    print("\n\nГОТОВО. Проверьте какой из шагов вернул HTTP 200 и шлагбаум открылся.")
    print("Обычно работает ШАГ 4 или ШАГ 6.")
