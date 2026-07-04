@echo off

:: ==== SETTINGS ====
set IP=192.168.90.219
set PORT=80
set USER=admin
set PASS=1qaz2wsxD
set RELAY=1
:: ==================

set BASE=http://%IP%:%PORT%
set AUTH=--digest -u %USER%:%PASS%

echo.
echo === ITC CAMERA BARRIER TEST ===
echo Camera: %BASE%
echo Model: iDS-TCM203-A (ITCCAM)
echo.

:: Write XML files
(
echo ^<?xml version="1.0" encoding="UTF-8"?^>
echo ^<BarrierControl^>
echo ^<barrierAction^>open^</barrierAction^>
echo ^</BarrierControl^>
) > barrier_open.xml

(
echo ^<?xml version="1.0" encoding="UTF-8"?^>
echo ^<BarrierControl^>
echo ^<barrierAction^>close^</barrierAction^>
echo ^</BarrierControl^>
) > barrier_close.xml

(
echo ^<?xml version="1.0" encoding="UTF-8"?^>
echo ^<IOPortData version="2.0" xmlns="http://www.isapi.org/ver20/XMLSchema"^>
echo ^<outputState^>active^</outputState^>
echo ^</IOPortData^>
) > relay_active.xml

echo XML files created.
echo.

:: ------------------------------------------------------------
echo [STEP 1] System capabilities (see what camera supports)
echo GET %BASE%/ISAPI/System/capabilities
echo.
curl %AUTH% -s %BASE%/ISAPI/System/capabilities
echo.
pause

:: ------------------------------------------------------------
echo [STEP 2] ITC capabilities
echo GET %BASE%/ISAPI/ITC/capabilities
echo.
curl %AUTH% -s %BASE%/ISAPI/ITC/capabilities
echo.
pause

:: ------------------------------------------------------------
echo [STEP 3] ITC channels info
echo GET %BASE%/ISAPI/ITC/channels/1
echo.
curl %AUTH% -s %BASE%/ISAPI/ITC/channels/1
echo.
pause

:: ------------------------------------------------------------
echo [STEP 4] IO outputs (alternative path)
echo GET %BASE%/ISAPI/System/IO/outputs
echo.
curl %AUTH% -s %BASE%/ISAPI/System/IO/outputs
echo.
pause

:: ------------------------------------------------------------
echo [STEP 5] OPEN BARRIER via ITC barrierControl
echo PUT %BASE%/ISAPI/ITC/barrierControl
echo.
curl %AUTH% -s -X PUT -H "Content-Type: application/xml" -d @barrier_open.xml %BASE%/ISAPI/ITC/barrierControl
echo.
pause

:: ------------------------------------------------------------
echo [STEP 6] OPEN BARRIER via ITC channel 1
echo PUT %BASE%/ISAPI/ITC/channels/1/barrierControl
echo.
curl %AUTH% -s -X PUT -H "Content-Type: application/xml" -d @barrier_open.xml %BASE%/ISAPI/ITC/channels/1/barrierControl
echo.
pause

:: ------------------------------------------------------------
echo [STEP 7] OPEN BARRIER via Traffic barrierControl
echo PUT %BASE%/ISAPI/Traffic/barrierControl
echo.
curl %AUTH% -s -X PUT -H "Content-Type: application/xml" -d @barrier_open.xml %BASE%/ISAPI/Traffic/barrierControl
echo.
pause

:: ------------------------------------------------------------
echo [STEP 8] OPEN BARRIER via Parking barrierControl
echo PUT %BASE%/ISAPI/Parking/barrierControl
echo.
curl %AUTH% -s -X PUT -H "Content-Type: application/xml" -d @barrier_open.xml %BASE%/ISAPI/Parking/barrierControl
echo.
pause

:: ------------------------------------------------------------
echo [STEP 9] IO output trigger via System path
echo PUT %BASE%/ISAPI/System/IO/outputs/%RELAY%/trigger
echo.
curl %AUTH% -s -X PUT -H "Content-Type: application/xml" -d @relay_active.xml %BASE%/ISAPI/System/IO/outputs/%RELAY%/trigger
echo.
pause

:: ------------------------------------------------------------
echo [STEP 10] CGI trigger (old firmware)
echo GET %BASE%/ISAPI/Event/triggers/IO-1
echo.
curl %AUTH% -s %BASE%/ISAPI/Event/triggers/IO-1
echo.
pause

echo.
echo === RESULT KEY ===
echo statusCode 1 = OK (worked!)
echo statusCode 3 = No permission
echo statusCode 4 = Invalid Operation (not supported)
echo statusCode 5 = Not Found
echo.
pause
