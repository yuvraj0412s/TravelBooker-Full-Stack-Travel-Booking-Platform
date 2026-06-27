@echo off
REM Quick Setup Script for Travel Booking System (Windows)

echo Setting up Travel Booking System...

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is required but not installed. Please install Python 3.8+
    pause
    exit /b 1
)

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

REM Create .env file from template if it doesn't exist
if not exist .env (
    echo Creating .env file from template...
    copy .env.template .env
    echo Please edit .env file with your configuration before running the application.
)

REM Create database and run migrations
echo Running database migrations...
python manage.py makemigrations accounts
python manage.py makemigrations bookings
python manage.py migrate

REM Collect static files
echo Collecting static files...
python manage.py collectstatic --noinput

REM Create superuser prompt
set /p response="Do you want to create a superuser account? (y/n): "
if /i "%response%"=="y" (
    python manage.py createsuperuser
)

echo Setup complete!
echo.
echo To start the development server:
echo 1. Activate virtual environment: venv\Scripts\activate.bat
echo 2. Start server: python manage.py runserver
echo 3. Open browser: http://127.0.0.1:8000/
echo.
echo To access admin panel:
echo Open browser: http://127.0.0.1:8000/admin/
pause
