#!/bin/bash
# Quick Setup Script for Travel Booking System

echo "Setting up Travel Booking System..."

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is required but not installed. Please install Python 3."
    exit 1
fi

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file from template if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.template .env
    echo "Please edit .env file with your configuration before running the application."
fi

# Create database and run migrations
echo "Running database migrations..."
python manage.py makemigrations accounts
python manage.py makemigrations bookings
python manage.py migrate

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

# Create superuser prompt
echo "Do you want to create a superuser account? (y/n)"
read -r response
if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    python manage.py createsuperuser
fi

echo "Setup complete!"
echo ""
echo "To start the development server:"
echo "1. Activate virtual environment: source venv/bin/activate"
echo "2. Start server: python manage.py runserver"
echo "3. Open browser: http://127.0.0.1:8000/"
echo ""
echo "To access admin panel:"
echo "Open browser: http://127.0.0.1:8000/admin/"
