# ============================================================
# ТЕСТ ШЛАГБАУМА ЧЕРЕЗ КАМЕРУ (PowerShell — без доп. установки)
# Запуск: правой кнопкой -> "Запустить с помощью PowerShell"
# или в терминале: powershell -ExecutionPolicy Bypass -File test_barrier_ps.ps1
# ============================================================

# ---- НАСТРОЙКИ — ЗАМЕНИТЬ НА СВОИ ----
$CAMERA_IP   = "192.168.1.100"
$CAMERA_PORT = 80
$USERNAME    = "admin"
$PASSWORD    = "12345"
$RELAY_ID    = 1
# ---------------------------------------

$BASE = "http://${CAMERA_IP}:${CAMERA_PORT}"
$cred = [System.Convert]::ToBase64String([System.Text.Encoding]::ASCII.GetBytes("${USERNAME}:${PASSWORD}"))

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  ТЕСТ ШЛАГБАУМА: $BASE" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  Логин: $USERNAME / Пароль: $PASSWORD / Реле: #$RELAY_ID"
Write-Host ""

# Функция для запроса с Digest-аутентификацией через curl.exe
function Invoke-CurlDigest {
    param(
        [string]$Method = "GET",
        [string]$Url,
        [string]$Body = "",
        [string]$ContentType = ""
    )

    $args_list = @(
        "--digest",
        "-u", "${USERNAME}:${PASSWORD}",
        "-s",
        "-w", "`nHTTP_STATUS:%{http_code}",
        "-X", $Method
    )
    if ($ContentType) { $args_list += @("-H", "Content-Type: $ContentType") }
    if ($Body)        { $args_list += @("-d", $Body) }
    $args_list += $Url

    $result = & curl.exe @args_list 2>&1
    return $result
}

# ============================================================
# ШАГ 1: Доступность камеры
# ============================================================
Write-Host "--- ШАГ 1: Проверка доступности (ping + deviceInfo) ---" -ForegroundColor Yellow
$pingResult = Test-Connection -ComputerName $CAMERA_IP -Count 1 -Quiet
if ($pingResult) {
    Write-Host "  PING: Камера доступна ($CAMERA_IP)" -ForegroundColor Green
} else {
    Write-Host "  PING: Камера НЕ отвечает ($CAMERA_IP)" -ForegroundColor Red
}
Write-Host ""
Write-Host "  GET $BASE/ISAPI/System/deviceInfo"
$r = Invoke-CurlDigest -Url "$BASE/ISAPI/System/deviceInfo"
Write-Host $r
Write-Host ""
Read-Host "  [Нажмите Enter для следующего шага]"

# ============================================================
# ШАГ 2: Список реле (alarm outputs)
# ============================================================
Write-Host "--- ШАГ 2: Список реле/выходов ---" -ForegroundColor Yellow
Write-Host "  GET $BASE/ISAPI/alarm/IO/outputs"
$r = Invoke-CurlDigest -Url "$BASE/ISAPI/alarm/IO/outputs"
Write-Host $r
Write-Host ""
Read-Host "  [Нажмите Enter для следующего шага]"

# ============================================================
# ШАГ 3: ОТКРЫТЬ ШЛАГБАУМ (основная команда)
# ============================================================
Write-Host "--- ШАГ 3: ОТКРЫТЬ ШЛАГБАУМ ---" -ForegroundColor Green
Write-Host "  PUT $BASE/ISAPI/alarm/IO/outputs/$RELAY_ID/trigger" -ForegroundColor Green
$xml = '<?xml version="1.0" encoding="UTF-8"?><IOPortData version="2.0" xmlns="http://www.isapi.org/ver20/XMLSchema"><outputState>active</outputState></IOPortData>'
$r = Invoke-CurlDigest -Method "PUT" -Url "$BASE/ISAPI/alarm/IO/outputs/$RELAY_ID/trigger" -Body $xml -ContentType "application/xml"
Write-Host $r
Write-Host ""
Read-Host "  [Нажмите Enter для следующего шага]"

# ============================================================
# ШАГ 4: Access Control open door (DS-K контроллеры)
# ============================================================
Write-Host "--- ШАГ 4: Access Control open door (DS-K) ---" -ForegroundColor Yellow
Write-Host "  PUT $BASE/ISAPI/AccessControl/RemoteControl/door/$RELAY_ID"
$xml2 = '<?xml version="1.0" encoding="UTF-8"?><RemoteControlDoor version="2.0" xmlns="http://www.isapi.org/ver20/XMLSchema"><cmd>open</cmd></RemoteControlDoor>'
$r = Invoke-CurlDigest -Method "PUT" -Url "$BASE/ISAPI/AccessControl/RemoteControl/door/$RELAY_ID" -Body $xml2 -ContentType "application/xml"
Write-Host $r
Write-Host ""
Read-Host "  [Нажмите Enter для следующего шага]"

# ============================================================
# ШАГ 5: Закрыть / сбросить реле (после теста)
# ============================================================
Write-Host "--- ШАГ 5: СБРОС реле (закрыть) ---" -ForegroundColor Magenta
Write-Host "  PUT $BASE/ISAPI/alarm/IO/outputs/$RELAY_ID/trigger"
$xml3 = '<?xml version="1.0" encoding="UTF-8"?><IOPortData version="2.0" xmlns="http://www.isapi.org/ver20/XMLSchema"><outputState>inactive</outputState></IOPortData>'
$r = Invoke-CurlDigest -Method "PUT" -Url "$BASE/ISAPI/alarm/IO/outputs/$RELAY_ID/trigger" -Body $xml3 -ContentType "application/xml"
Write-Host $r
Write-Host ""

# ============================================================
# ИТОГ
# ============================================================
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  РАСШИФРОВКА HTTP КОДОВ:" -ForegroundColor Cyan
Write-Host "  200 = OK, команда принята" -ForegroundColor Green
Write-Host "  401 = Неверный логин/пароль" -ForegroundColor Red
Write-Host "  404 = Этот URL не поддерживается камерой" -ForegroundColor Red
Write-Host "  000 = Камера недоступна по сети" -ForegroundColor Red
Write-Host "============================================================" -ForegroundColor Cyan
Read-Host "Готово. Нажмите Enter для выхода"
