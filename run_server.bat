@echo off
REM Batch file to run Django server with correct settings to fix COOP header issue

echo Activating virtual environment...
call .venv\Scripts\activate.bat

echo Setting environment variables...
set USE_HTTPS=False
set DJANGO_SETTINGS_MODULE=jarima_maydon.settings

echo Starting Django server...
echo.
echo The Cross-Origin-Opener-Policy header issue should now be fixed.
echo Server will be available at: http://localhost:8000
echo.
echo Press Ctrl+C to stop the server
echo.

python manage.py runserver localhost:8000

pause
