@echo off

:: ==== SETTINGS ====
set APP_KEY=gral72zhbbd8e4i4kh75hqgvxb8y7cra
set SECRET_KEY=73j3uc0axw89x5xhcq7pmc68fsddyxr9
set TOKEN_URL=https://api.hik-partner.com/api/hpcgw/v1/token/get
:: Camera serial number (from STEP 2 earlier: iDS-TCM203-A G20251029AIGH7938328)
set SERIAL=G20251029AIGH7938328
:: ==================

echo.
echo === HIKVISION CLOUD BARRIER TEST ===
echo Serial: %SERIAL%
echo.

:: Write token request JSON
(
echo {"appKey":"%APP_KEY%","secretKey":"%SECRET_KEY%"}
) > token_req.json

:: Write IO output XML (active)
(
echo ^<?xml version="1.0" encoding="UTF-8"?^>
echo ^<IOOutputPort version="2.0" xmlns="http://www.isapi.org/ver20/XMLSchema"^>
echo ^<id^>1^</id^>
echo ^<PowerOnState^>
echo ^<outputState^>pulse^</outputState^>
echo ^</PowerOnState^>
echo ^</IOOutputPort^>
) > cloud_io_pulse.xml

echo.
echo [STEP 1] Get token from Hikvision cloud
echo POST %TOKEN_URL%
echo.
curl -s -X POST -H "Content-Type: application/json" -d @token_req.json %TOKEN_URL%
echo.
echo.
echo --- Copy the token and areaDomain from above response ---
echo --- Then paste them below and run STEP 2 manually ---
echo.
pause

:: ------------------------------------------------------------
echo [STEP 2] Manual: set TOKEN and AREA_DOMAIN from step 1
echo.
echo Example from response:
echo   "accessToken": "abc123..."
echo   "areaDomain": "https://xyz.hik-partner.com"
echo.
set /p TOKEN=Paste accessToken here:
set /p AREA=Paste areaDomain here:
echo.

:: ------------------------------------------------------------
echo [STEP 3] List devices in cloud (check serial is registered)
echo GET %AREA%/api/hpcgw/v1/device/list
echo.
curl -s -X POST -H "Content-Type: application/json" -H "Authorization: Bearer %TOKEN%" -d "{\"page\":1,\"pageSize\":10,\"siteId\":\"8a69861495f68da70195fbc0009f1fbe\"}" %AREA%/api/hpcgw/v1/device/list
echo.
pause

:: ------------------------------------------------------------
echo [STEP 4] OPEN BARRIER via cloud transparent ISAPI
echo PUT %AREA%/api/hpcgw/v1/device/transparent/ISAPI/System/IO/outputs/1
echo x-devserial: %SERIAL%
echo.
curl -s -X PUT ^
  -H "Content-Type: application/xml" ^
  -H "Authorization: Bearer %TOKEN%" ^
  -H "x-devserial: %SERIAL%" ^
  -d @cloud_io_pulse.xml ^
  %AREA%/api/hpcgw/v1/device/transparent/ISAPI/System/IO/outputs/1
echo.
pause

:: ------------------------------------------------------------
echo [STEP 5] OPEN BARRIER via cloud - alarm IO path
echo PUT %AREA%/api/hpcgw/v1/device/transparent/ISAPI/alarm/IO/outputs/1/trigger
echo.
(
echo ^<?xml version="1.0" encoding="UTF-8"?^>
echo ^<IOPortData version="2.0" xmlns="http://www.isapi.org/ver20/XMLSchema"^>
echo ^<outputState^>active^</outputState^>
echo ^</IOPortData^>
) > cloud_alarm.xml

curl -s -X PUT ^
  -H "Content-Type: application/xml" ^
  -H "Authorization: Bearer %TOKEN%" ^
  -H "x-devserial: %SERIAL%" ^
  -d @cloud_alarm.xml ^
  %AREA%/api/hpcgw/v1/device/transparent/ISAPI/alarm/IO/outputs/1/trigger
echo.
pause

echo.
echo === statusCode 0 in JSON = cloud accepted ===
echo === statusCode 1 in XML  = ISAPI command OK ===
echo.
pause
