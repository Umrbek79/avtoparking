@echo off

:: ==== SETTINGS ====
set IP=192.168.1.100
set PORT=80
set USER=admin
set PASS=12345
set RELAY=1
:: ==================

set BASE=http://%IP%:%PORT%

echo.
echo === BARRIER TEST ===
echo Camera: %BASE%
echo Login: %USER%  Pass: %PASS%
echo.

:: Write XML files
(
echo ^<?xml version="1.0" encoding="UTF-8"?^>
echo ^<IOPortData version="2.0" xmlns="http://www.isapi.org/ver20/XMLSchema"^>
echo ^<outputState^>active^</outputState^>
echo ^</IOPortData^>
) > relay_active.xml

(
echo ^<?xml version="1.0" encoding="UTF-8"?^>
echo ^<IOPortData version="2.0" xmlns="http://www.isapi.org/ver20/XMLSchema"^>
echo ^<outputState^>inactive^</outputState^>
echo ^</IOPortData^>
) > relay_inactive.xml

(
echo ^<?xml version="1.0" encoding="UTF-8"?^>
echo ^<RemoteControlDoor version="2.0" xmlns="http://www.isapi.org/ver20/XMLSchema"^>
echo ^<cmd^>open^</cmd^>
echo ^</RemoteControlDoor^>
) > door_open.xml

echo XML files created OK
echo.

:: ------------------------------------------------------------
echo [STEP 1] Ping camera
ping -n 1 %IP%
echo.
pause

:: ------------------------------------------------------------
echo [STEP 2] Device info
echo GET %BASE%/ISAPI/System/deviceInfo
curl --digest -u %USER%:%PASS% -s %BASE%/ISAPI/System/deviceInfo
echo.
pause

:: ------------------------------------------------------------
echo [STEP 3] List alarm outputs
echo GET %BASE%/ISAPI/alarm/IO/outputs
curl --digest -u %USER%:%PASS% -s %BASE%/ISAPI/alarm/IO/outputs
echo.
pause

:: ------------------------------------------------------------
echo [STEP 4] OPEN BARRIER - relay trigger
echo PUT %BASE%/ISAPI/alarm/IO/outputs/%RELAY%/trigger
curl --digest -u %USER%:%PASS% -s -X PUT -H "Content-Type: application/xml" -d @relay_active.xml %BASE%/ISAPI/alarm/IO/outputs/%RELAY%/trigger
echo.
pause

:: ------------------------------------------------------------
echo [STEP 5] Access Control open door (DS-K series)
echo PUT %BASE%/ISAPI/AccessControl/RemoteControl/door/%RELAY%
curl --digest -u %USER%:%PASS% -s -X PUT -H "Content-Type: application/xml" -d @door_open.xml %BASE%/ISAPI/AccessControl/RemoteControl/door/%RELAY%
echo.
pause

:: ------------------------------------------------------------
echo [STEP 6] Reset relay (close)
echo PUT %BASE%/ISAPI/alarm/IO/outputs/%RELAY%/trigger
curl --digest -u %USER%:%PASS% -s -X PUT -H "Content-Type: application/xml" -d @relay_inactive.xml %BASE%/ISAPI/alarm/IO/outputs/%RELAY%/trigger
echo.

echo.
echo === HTTP STATUS CODES ===
echo 200 = OK, command accepted
echo 401 = Wrong login/password
echo 404 = URL not supported by camera
echo 000 = Camera not reachable
echo.
pause
