
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from .models import TravelOption, Booking
from .forms import TravelSearchForm, BookingForm

def home(request):
    """Home page with search functionality"""
    form = TravelSearchForm(request.GET or None)
    travel_options = TravelOption.objects.filter(
        departure_datetime__gte=timezone.now(),
        available_seats__gt=0
    )
    
    if form.is_valid():
        if form.cleaned_data['travel_type']:
            travel_options = travel_options.filter(travel_type=form.cleaned_data['travel_type'])
        if form.cleaned_data['source']:
            travel_options = travel_options.filter(source__icontains=form.cleaned_data['source'])
        if form.cleaned_data['destination']:
            travel_options = travel_options.filter(destination__icontains=form.cleaned_data['destination'])
        if form.cleaned_data['departure_date']:
            travel_options = travel_options.filter(departure_datetime__date=form.cleaned_data['departure_date'])
    
    # Pagination
    paginator = Paginator(travel_options, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'form': form,
        'page_obj': page_obj,
        'travel_options': page_obj,
    }
    return render(request, 'bookings/home.html', context)

def travel_detail(request, travel_id):
    """Travel option detail view"""
    travel_option = get_object_or_404(TravelOption, id=travel_id)
    return render(request, 'bookings/travel_detail.html', {'travel_option': travel_option})

@login_required
def book_travel(request, travel_id):
    """Book a travel option"""
    travel_option = get_object_or_404(TravelOption, id=travel_id)
    
    if travel_option.available_seats <= 0:
        messages.error(request, 'No seats available for this travel option.')
        return redirect('bookings:travel_detail', travel_id=travel_id)
    
    if request.method == 'POST':
        form = BookingForm(request.POST, travel_option=travel_option)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.travel_option = travel_option
            booking.passenger_details = form.cleaned_data['passenger_names']
            booking.save()
            
            messages.success(request, f'Booking confirmed! Your booking ID is {booking.booking_id}')
            return redirect('bookings:booking_detail', booking_id=booking.booking_id)
    else:
        form = BookingForm(travel_option=travel_option)
    
    context = {
        'form': form,
        'travel_option': travel_option,
    }
    return render(request, 'bookings/book_travel.html', context)

@login_required
def my_bookings(request):
    """User's bookings list"""
    bookings = Booking.objects.filter(user=request.user)
    
    # Filter by status if requested
    status_filter = request.GET.get('status')
    if status_filter:
        bookings = bookings.filter(status=status_filter)
    
    # Pagination
    paginator = Paginator(bookings, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'bookings': page_obj,
        'status_filter': status_filter,
    }
    return render(request, 'bookings/my_bookings.html', context)

@login_required
def booking_detail(request, booking_id):
    """Booking detail view"""
    booking = get_object_or_404(Booking, booking_id=booking_id, user=request.user)
    return render(request, 'bookings/booking_detail.html', {'booking': booking})

@login_required
def cancel_booking(request, booking_id):
    """Cancel a booking"""
    booking = get_object_or_404(Booking, booking_id=booking_id, user=request.user)
    
    if booking.status != 'confirmed':
        messages.error(request, 'This booking cannot be cancelled.')
        return redirect('bookings:booking_detail', booking_id=booking_id)
    
    if request.method == 'POST':
        booking.cancel_booking()
        messages.success(request, 'Booking cancelled successfully.')
        return redirect('bookings:my_bookings')
    
    return render(request, 'bookings/cancel_booking.html', {'booking': booking})

def search_travel(request):
    """Advanced search page"""
    form = TravelSearchForm(request.GET or None)
    travel_options = TravelOption.objects.filter(
        departure_datetime__gte=timezone.now(),
        available_seats__gt=0
    )
    
    # Search query
    query = request.GET.get('q')
    if query:
        travel_options = travel_options.filter(
            Q(source__icontains=query) | 
            Q(destination__icontains=query) |
            Q(travel_id__icontains=query)
        )
    
    if form.is_valid():
        if form.cleaned_data['travel_type']:
            travel_options = travel_options.filter(travel_type=form.cleaned_data['travel_type'])
        if form.cleaned_data['source']:
            travel_options = travel_options.filter(source__icontains=form.cleaned_data['source'])
        if form.cleaned_data['destination']:
            travel_options = travel_options.filter(destination__icontains=form.cleaned_data['destination'])
        if form.cleaned_data['departure_date']:
            travel_options = travel_options.filter(departure_datetime__date=form.cleaned_data['departure_date'])
    
    # Sorting
    sort_by = request.GET.get('sort', 'departure_datetime')
    if sort_by in ['price', '-price', 'departure_datetime', '-departure_datetime']:
        travel_options = travel_options.order_by(sort_by)
    
    # Pagination
    paginator = Paginator(travel_options, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'form': form,
        'page_obj': page_obj,
        'travel_options': page_obj,
        'query': query,
        'sort_by': sort_by,
    }
    return render(request, 'bookings/search_travel.html', context)
