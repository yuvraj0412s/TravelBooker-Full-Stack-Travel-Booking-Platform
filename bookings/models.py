
import uuid
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.utils import timezone

class TravelOption(models.Model):
    TRAVEL_TYPES = [
        ('flight', 'Flight'),
        ('train', 'Train'),
        ('bus', 'Bus'),
    ]
    
    travel_id = models.CharField(max_length=20, unique=True, editable=False)
    travel_type = models.CharField(max_length=10, choices=TRAVEL_TYPES)
    source = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    departure_datetime = models.DateTimeField()
    arrival_datetime = models.DateTimeField(null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    available_seats = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    total_seats = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['departure_datetime']
    
    def __str__(self):
        return f"{self.travel_id} - {self.source} to {self.destination}"
    
    def save(self, *args, **kwargs):
        if not self.travel_id:
            # Generate travel ID based on type and timestamp
            prefix = self.travel_type.upper()[:2]
            self.travel_id = f"{prefix}{timezone.now().strftime('%Y%m%d%H%M%S')}"
        super().save(*args, **kwargs)

class Booking(models.Model):
    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('pending', 'Pending'),
    ]
    
    booking_id = models.CharField(max_length=20, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    travel_option = models.ForeignKey(TravelOption, on_delete=models.CASCADE, related_name='bookings')
    number_of_seats = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    booking_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='confirmed')
    passenger_details = models.JSONField(default=list, blank=True)
    
    class Meta:
        ordering = ['-booking_date']
    
    def __str__(self):
        return f"Booking {self.booking_id} - {self.user.username}"
    
    def save(self, *args, **kwargs):
        if not self.booking_id:
            # Generate unique booking ID
            self.booking_id = f"BK{timezone.now().strftime('%Y%m%d%H%M%S')}{str(uuid.uuid4())[:4].upper()}"
        
        # Calculate total price
        if self.travel_option and self.number_of_seats:
            self.total_price = self.travel_option.price * self.number_of_seats
        
        super().save(*args, **kwargs)
        
        # Update available seats in travel option
        if self.pk and self.status == 'confirmed':
            self.travel_option.available_seats = max(0, self.travel_option.available_seats - self.number_of_seats)
            self.travel_option.save()
    
    def cancel_booking(self):
        if self.status == 'confirmed':
            self.status = 'cancelled'
            # Restore available seats
            self.travel_option.available_seats += self.number_of_seats
            self.travel_option.save()
            self.save()
