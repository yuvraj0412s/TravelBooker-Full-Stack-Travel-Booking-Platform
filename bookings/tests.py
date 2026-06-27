from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from .models import TravelOption, Booking


class TravelOptionModelTest(TestCase):
    def setUp(self):
        self.travel_option = TravelOption.objects.create(
            travel_type='flight',
            source='Mumbai',
            destination='Delhi',
            departure_datetime=timezone.now() + timedelta(days=1),
            price=Decimal('5500.00'),
            available_seats=120,
            total_seats=150
        )

    def test_travel_option_creation(self):
        self.assertTrue(isinstance(self.travel_option, TravelOption))
        self.assertEqual(self.travel_option.source, 'Mumbai')
        self.assertEqual(self.travel_option.destination, 'Delhi')
        self.assertEqual(self.travel_option.travel_type, 'flight')
        self.assertTrue(self.travel_option.travel_id.startswith('FL'))

    def test_travel_option_str(self):
        expected_str = f"{self.travel_option.travel_id} - Mumbai to Delhi"
        self.assertEqual(str(self.travel_option), expected_str)


class BookingModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        self.travel_option = TravelOption.objects.create(
            travel_type='train',
            source='Delhi',
            destination='Kolkata',
            departure_datetime=timezone.now() + timedelta(days=2),
            price=Decimal('1200.00'),
            available_seats=80,
            total_seats=100
        )

    def test_booking_creation(self):
        booking = Booking.objects.create(
            user=self.user,
            travel_option=self.travel_option,
            number_of_seats=2,
            passenger_details=['John Doe', 'Jane Doe']
        )
        
        self.assertTrue(isinstance(booking, Booking))
        self.assertEqual(booking.user, self.user)
        self.assertEqual(booking.travel_option, self.travel_option)
        self.assertEqual(booking.number_of_seats, 2)
        self.assertEqual(booking.total_price, Decimal('2400.00'))
        self.assertTrue(booking.booking_id.startswith('BK'))

    def test_booking_cancel(self):
        booking = Booking.objects.create(
            user=self.user,
            travel_option=self.travel_option,
            number_of_seats=2,
            passenger_details=['John Doe', 'Jane Doe']
        )
        
        original_available_seats = self.travel_option.available_seats
        booking.cancel_booking()
        
        self.travel_option.refresh_from_db()
        self.assertEqual(booking.status, 'cancelled')
        self.assertEqual(
            self.travel_option.available_seats, 
            original_available_seats + booking.number_of_seats
        )


class BookingViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        self.travel_option = TravelOption.objects.create(
            travel_type='bus',
            source='Bangalore',
            destination='Chennai',
            departure_datetime=timezone.now() + timedelta(days=3),
            price=Decimal('800.00'),
            available_seats=35,
            total_seats=40
        )

    def test_home_view(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Find Your Perfect Journey')

    def test_travel_detail_view(self):
        response = self.client.get(f'/travel/{self.travel_option.id}/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.travel_option.travel_id)

    def test_search_travel_view(self):
        response = self.client.get('/search/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Search Travel Options')

    def test_book_travel_view_requires_login(self):
        response = self.client.get(f'/travel/{self.travel_option.id}/book/')
        self.assertEqual(response.status_code, 302)  # Redirect to login

    def test_book_travel_view_authenticated(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(f'/travel/{self.travel_option.id}/book/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Book Your Journey')

    def test_my_bookings_view_requires_login(self):
        response = self.client.get('/my-bookings/')
        self.assertEqual(response.status_code, 302)  # Redirect to login

    def test_booking_creation_process(self):
        self.client.login(username='testuser', password='testpass123')
        
        # Test booking form submission
        response = self.client.post(f'/travel/{self.travel_option.id}/book/', {
            'number_of_seats': 2,
            'passenger_names': 'John Doe\nJane Doe'
        })
        
        # Should redirect after successful booking
        self.assertEqual(response.status_code, 302)
        
        # Check if booking was created
        booking = Booking.objects.filter(user=self.user).first()
        self.assertIsNotNone(booking)
        self.assertEqual(booking.number_of_seats, 2)


class UserAccountsTest(TestCase):
    def setUp(self):
        self.client = Client()

    def test_user_registration(self):
        response = self.client.post('/accounts/register/', {
            'username': 'newuser',
            'first_name': 'New',
            'last_name': 'User',
            'email': 'newuser@example.com',
            'password1': 'complexpass123',
            'password2': 'complexpass123'
        })
        
        # Should redirect after successful registration
        self.assertEqual(response.status_code, 302)
        
        # Check if user was created
        user = User.objects.filter(username='newuser').first()
        self.assertIsNotNone(user)
        self.assertEqual(user.email, 'newuser@example.com')

    def test_user_login(self):
        # Create a user first
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        response = self.client.post('/accounts/login/', {
            'username': 'testuser',
            'password': 'testpass123'
        })
        
        # Should redirect after successful login
        self.assertEqual(response.status_code, 302)
        
        # Check if user is logged in
        user = response.wsgi_request.user if hasattr(response, 'wsgi_request') else None
        self.assertTrue(user is None or user.is_authenticated)


class SearchFunctionalityTest(TestCase):
    def setUp(self):
        self.client = Client()
        
        # Create test travel options
        TravelOption.objects.create(
            travel_type='flight',
            source='Mumbai',
            destination='Delhi',
            departure_datetime=timezone.now() + timedelta(days=1),
            price=Decimal('5500.00'),
            available_seats=120,
            total_seats=150
        )
        
        TravelOption.objects.create(
            travel_type='train',
            source='Mumbai',
            destination='Pune',
            departure_datetime=timezone.now() + timedelta(days=2),
            price=Decimal('500.00'),
            available_seats=80,
            total_seats=100
        )

    def test_search_by_type(self):
        response = self.client.get('/?travel_type=flight')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Flight')

    def test_search_by_source(self):
        response = self.client.get('/?source=Mumbai')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Mumbai')

    def test_search_by_destination(self):
        response = self.client.get('/?destination=Delhi')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Delhi')

    def test_advanced_search(self):
        response = self.client.get('/search/?travel_type=train&source=Mumbai')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Train')
        self.assertContains(response, 'Mumbai')
