# Travel Booking System

A comprehensive Django-based travel booking application that allows users to search, book, and manage travel options including flights, trains, and buses.

## Features

### User Management
- User registration and authentication
- Profile management
- Password reset functionality

### Travel Options
- Browse available travel options (flights, trains, buses)
- Advanced search and filtering
- Real-time seat availability
- Detailed travel information

### Booking System
- Easy booking process with passenger details
- Booking confirmation and management
- Cancellation functionality
- Booking history and status tracking

### Admin Features
- Admin panel for managing travel options
- Booking management and reporting
- User management

## Technology Stack
- **Backend**: Django 4.2.7
- **Database**: SQLite (development) / MySQL (production)
- **Frontend**: Bootstrap 5, HTML5, CSS3, JavaScript
- **Authentication**: Django's built-in authentication system

## Installation & Setup

### Prerequisites
- Python 3.8+
- pip
- virtualenv (recommended)
- MySQL (for production)

### Local Development Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd travel_booking
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Database Configuration**
   
   For development (SQLite):
   The project is configured to use SQLite by default for development.
   
   For production (MySQL):
   - Install MySQL server
   - Create a database named 'travel_booking_db'
   - Update the database settings in `travel_booking/settings.py`:
   
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.mysql',
           'NAME': 'travel_booking_db',
           'USER': 'your_mysql_username',
           'PASSWORD': 'your_mysql_password',
           'HOST': 'localhost',
           'PORT': '3306',
       }
   }
   ```

5. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py makemigrations accounts
   python manage.py makemigrations bookings
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Load sample data (optional)**
   ```bash
   python manage.py shell
   ```
   
   Then run the following Python commands to create sample travel options:
   
   ```python
   from bookings.models import TravelOption
   from django.utils import timezone
   from datetime import timedelta
   
   # Create sample travel options
   TravelOption.objects.create(
       travel_type='flight',
       source='Mumbai',
       destination='Delhi',
       departure_datetime=timezone.now() + timedelta(days=1),
       price=5500.00,
       available_seats=120,
       total_seats=150
   )
   
   TravelOption.objects.create(
       travel_type='train',
       source='Delhi',
       destination='Kolkata',
       departure_datetime=timezone.now() + timedelta(days=2),
       price=1200.00,
       available_seats=80,
       total_seats=100
   )
   
   TravelOption.objects.create(
       travel_type='bus',
       source='Bangalore',
       destination='Chennai',
       departure_datetime=timezone.now() + timedelta(days=3),
       price=800.00,
       available_seats=35,
       total_seats=40
   )
   ```

8. **Run the development server**
   ```bash
   python manage.py runserver
   ```

9. **Access the application**
   - Open your browser and go to `http://127.0.0.1:8000/`
   - Admin panel: `http://127.0.0.1:8000/admin/`

## Project Structure

```
travel_booking/
├── manage.py
├── requirements.txt
├── README.md
├── travel_booking/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── accounts/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── forms.py
│   └── templates/
├── bookings/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── forms.py
│   └── templates/
└── templates/
    └── base.html
```

## Key Features Implementation

### Models
- **User Profile**: Extended user model with additional fields
- **Travel Option**: Complete travel information with seat management
- **Booking**: Comprehensive booking system with passenger details

### Views & URLs
- Home page with search functionality
- Advanced search and filtering
- Booking flow with validation
- User dashboard and booking management
- Admin interface integration

### Templates
- Responsive design using Bootstrap 5
- Mobile-friendly interface
- Interactive forms and validation
- Real-time price calculation

### Security Features
- CSRF protection
- User authentication and authorization
- Form validation and sanitization
- SQL injection protection

## Testing

Run the test suite:
```bash
python manage.py test
```

## Production Deployment

### Environment Variables
Create a `.env` file for production settings:
```
SECRET_KEY=your-secret-key-here
DEBUG=False
DATABASE_URL=mysql://user:password@host:port/dbname
```

### Static Files
```bash
python manage.py collectstatic
```

### Deployment Platforms
- **AWS**: Use EC2 with RDS for MySQL
- **PythonAnywhere**: Easy deployment platform
- **Heroku**: With PostgreSQL addon
- **DigitalOcean**: Droplet with MySQL

## API Endpoints

### Public Endpoints
- `/` - Home page with search
- `/search/` - Advanced search
- `/accounts/register/` - User registration
- `/accounts/login/` - User login

### Protected Endpoints (Login Required)
- `/travel/<id>/book/` - Book travel
- `/my-bookings/` - User bookings
- `/booking/<id>/` - Booking details
- `/booking/<id>/cancel/` - Cancel booking
- `/accounts/profile/` - User profile

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new features
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions:
1. Check the documentation
2. Search existing issues
3. Create a new issue with detailed information

## Future Enhancements

- Payment gateway integration
- Email notifications
- SMS alerts
- Mobile app
- API development
- Advanced reporting
- Multi-language support
