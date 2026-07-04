@echo off

:: ==== SETTINGS ====
set IP=192.168.90.219
set PORT=80
set USER=admin
set PASS=1qaz2wsxD
set OUT=1
:: ==================

set BASE=http://%IP%:%PORT%
set AUTH=--digest -u %USER%:%PASS%

echo.
echo === IO OUTPUT CONTROL TEST ===
echo Camera: %BASE%
echo IO output port: #%OUT%
echo.

:: Write XML files
(
echo ^<?xml version="1.0" encoding="UTF-8"?^>
echo ^<IOOutputPort version="2.0" xmlns="http://www.isapi.org/ver20/XMLSchema"^>
echo ^<id^>%OUT%^</id^>
echo ^<PowerOnState^>
echo ^<outputState^>pulse^</outputState^>
echo ^</PowerOnState^>
echo ^</IOOutputPort^>
) > io_pulse.xml

(
echo ^<?xml version="1.0" encoding="UTF-8"?^>
echo ^<IOOutputPort version="2.0" xmlns="http://www.isapi.org/ver20/XMLSchema"^>
echo ^<id^>%OUT%^</id^>
echo ^<PowerOnState^>
echo ^<outputState^>high^</outputState^>
echo ^</PowerOnState^>
echo ^</IOOutputPort^>
) > io_high.xml

(
echo ^<?xml version="1.0" encoding="UTF-8"?^>
echo ^<IOOutputPort version="2.0" xmlns="http://www.isapi.org/ver20/XMLSchema"^>
echo ^<id^>%OUT%^</id^>
echo ^<PowerOnState^>
echo ^<outputState^>low^</outputState^>
echo ^</PowerOnState^>
echo ^</IOOutputPort^>
) > io_low.xml

echo XML files created.
echo.

:: ------------------------------------------------------------
echo [STEP 1] Get current state of output #%OUT%
echo GET %BASE%/ISAPI/System/IO/outputs/%OUT%
echo.
curl %AUTH% -s %BASE%/ISAPI/System/IO/outputs/%OUT%
echo.
pause

:: ------------------------------------------------------------
echo [STEP 2] OPEN BARRIER - set output to HIGH
echo PUT %BASE%/ISAPI/System/IO/outputs/%OUT%
echo.
curl %AUTH% -s -X PUT -H "Content-Type: application/xml" -d @io_high.xml %BASE%/ISAPI/System/IO/outputs/%OUT%
echo.
pause

:: ------------------------------------------------------------
echo [STEP 3] CLOSE - set output back to LOW
echo PUT %BASE%/ISAPI/System/IO/outputs/%OUT%
echo.
curl %AUTH% -s -X PUT -H "Content-Type: application/xml" -d @io_low.xml %BASE%/ISAPI/System/IO/outputs/%OUT%
echo.
pause

:: ------------------------------------------------------------
echo [STEP 4] OPEN BARRIER - PULSE (one-shot trigger, best option)
echo PUT %BASE%/ISAPI/System/IO/outputs/%OUT%
echo.
curl %AUTH% -s -X PUT -H "Content-Type: application/xml" -d @io_pulse.xml %BASE%/ISAPI/System/IO/outputs/%OUT%
echo.
pause

:: ------------------------------------------------------------
echo [STEP 5] Try output #2 with PULSE
echo PUT %BASE%/ISAPI/System/IO/outputs/2
echo.
(
echo ^<?xml version="1.0" encoding="UTF-8"?^>
echo ^<IOOutputPort version="2.0" xmlns="http://www.isapi.org/ver20/XMLSchema"^>
echo ^<id^>2^</id^>
echo ^<PowerOnState^>
echo ^<outputState^>pulse^</outputState^>
echo ^</PowerOnState^>
echo ^</IOOutputPort^>
) > io_pulse2.xml
curl %AUTH% -s -X PUT -H "Content-Type: application/xml" -d @io_pulse2.xml %BASE%/ISAPI/System/IO/outputs/2
echo.
pause

:: ------------------------------------------------------------
echo [STEP 6] SyncSignalOutput (isSupportSyncSignalOutput=true)
echo GET %BASE%/ISAPI/ITC/syncSignalOutput
echo.
curl %AUTH% -s %BASE%/ISAPI/ITC/syncSignalOutput
echo.
pause

echo.
echo === statusCode 1 = SUCCESS ===
echo === statusCode 4 = not supported ===
echo.
pause
