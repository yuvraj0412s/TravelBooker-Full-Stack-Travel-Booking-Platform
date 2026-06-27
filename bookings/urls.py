
from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
    path('', views.home, name='home'),
    path('search/', views.search_travel, name='search_travel'),
    path('travel/<int:travel_id>/', views.travel_detail, name='travel_detail'),
    path('travel/<int:travel_id>/book/', views.book_travel, name='book_travel'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('booking/<str:booking_id>/', views.booking_detail, name='booking_detail'),
    path('booking/<str:booking_id>/cancel/', views.cancel_booking, name='cancel_booking'),
]
