@echo off
setlocal enabledelayedexpansion

:: ==== SETTINGS ====
set USER=admin
set PASS=1qaz2wsxD
:: DS-K1T342MFX-E1 serial: FG3147005
:: Find its IP first (STEP 1 - ping sweep)
:: Then set it here:
set DSK_IP=192.168.90.
:: ==================

echo.
echo === DS-K1T342MFX-E1 BARRIER CONTROLLER TEST ===
echo Device: DS-K1T342MFX-E1 (serial FG3147005)
echo This is the ACCESS CONTROL TERMINAL - controls the barrier
echo.

:: Write XML for door open
(
echo ^<?xml version="1.0" encoding="UTF-8"?^>
echo ^<RemoteControlDoor version="2.0" xmlns="http://www.isapi.org/ver20/XMLSchema"^>
echo ^<cmd^>open^</cmd^>
echo ^</RemoteControlDoor^>
) > dsk_open.xml

(
echo ^<?xml version="1.0" encoding="UTF-8"?^>
echo ^<RemoteControlDoor version="2.0" xmlns="http://www.isapi.org/ver20/XMLSchema"^>
echo ^<cmd^>close^</cmd^>
echo ^</RemoteControlDoor^>
) > dsk_close.xml

:: ------------------------------------------------------------
echo [STEP 1] Ping sweep - find DS-K1T342MFX-E1 on 192.168.90.x
echo Scanning 192.168.90.1 - 192.168.90.254 (may take 1-2 min)
echo Looking for the access control terminal...
echo.
for /L %%i in (1,1,254) do (
    ping -n 1 -w 100 192.168.90.%%i >nul 2>&1
    if !errorlevel!==0 echo   192.168.90.%%i - ALIVE
)
echo.
echo Done. Known devices:
echo   192.168.90.88  - iDS-TCM203-A camera
echo   192.168.90.219 - iDS-TCM203-A camera
echo   ?.?.?.?        - DS-K1T342MFX-E1 access control (find it above)
echo.
pause

:: ------------------------------------------------------------
echo [STEP 2] Enter the IP of DS-K1T342MFX-E1
set /p DSK_IP=Enter IP of DS-K1T342MFX-E1:
echo.
set BASE=http://%DSK_IP%

:: ------------------------------------------------------------
echo [STEP 3] Check device info
echo GET %BASE%/ISAPI/System/deviceInfo
echo.
curl --digest -u %USER%:%PASS% -s %BASE%/ISAPI/System/deviceInfo
echo.
pause

:: ------------------------------------------------------------
echo [STEP 4] Check doors list
echo GET %BASE%/ISAPI/AccessControl/Door
echo.
curl --digest -u %USER%:%PASS% -s %BASE%/ISAPI/AccessControl/Door
echo.
pause

:: ------------------------------------------------------------
echo [STEP 5] OPEN BARRIER - door 1
echo PUT %BASE%/ISAPI/AccessControl/RemoteControl/door/1
echo.
curl --digest -u %USER%:%PASS% -s -X PUT -H "Content-Type: application/xml" -d @dsk_open.xml %BASE%/ISAPI/AccessControl/RemoteControl/door/1
echo.
pause

:: ------------------------------------------------------------
echo [STEP 6] Also try cloud transparent with correct serial FG3147005
echo.
set TOKEN=hpc.5Ga25ay2LAFYkITuel90SIdE9pYvU6Cg
set AREA=https://apiisgp.hik-partner.com
set SERIAL=FG3147005
echo PUT %AREA%/api/hpcgw/v1/device/transparent/ISAPI/AccessControl/RemoteControl/door/1
echo x-devserial: %SERIAL%
echo.
curl -s -X PUT ^
  -H "Content-Type: application/xml" ^
  -H "Authorization: Bearer %TOKEN%" ^
  -H "x-devserial: %SERIAL%" ^
  -d @dsk_open.xml ^
  %AREA%/api/hpcgw/v1/device/transparent/ISAPI/AccessControl/RemoteControl/door/1
echo.
pause

echo.
echo === statusCode 1 in XML = SUCCESS, barrier opened ===
echo.
pause
