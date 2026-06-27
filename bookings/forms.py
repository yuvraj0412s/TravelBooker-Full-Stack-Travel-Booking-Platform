
from django import forms
from django.core.exceptions import ValidationError
from .models import Booking, TravelOption

class TravelSearchForm(forms.Form):
    TRAVEL_TYPES = [
        ('', 'All Types'),
        ('flight', 'Flight'),
        ('train', 'Train'),
        ('bus', 'Bus'),
    ]
    
    travel_type = forms.ChoiceField(choices=TRAVEL_TYPES, required=False)
    source = forms.CharField(max_length=100, required=False)
    destination = forms.CharField(max_length=100, required=False)
    departure_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['source'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Source city'})
        self.fields['destination'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Destination city'})
        self.fields['travel_type'].widget.attrs.update({'class': 'form-control'})
        self.fields['departure_date'].widget.attrs.update({'class': 'form-control'})

class BookingForm(forms.ModelForm):
    passenger_names = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Enter passenger names (one per line)'}),
        help_text='Enter one passenger name per line'
    )
    
    class Meta:
        model = Booking
        fields = ['number_of_seats', 'passenger_names']
        widgets = {
            'number_of_seats': forms.NumberInput(attrs={'min': 1, 'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.travel_option = kwargs.pop('travel_option', None)
        super().__init__(*args, **kwargs)
        
        if self.travel_option:
            self.fields['number_of_seats'].widget.attrs['max'] = self.travel_option.available_seats
    
    def clean_number_of_seats(self):
        seats = self.cleaned_data['number_of_seats']
        if self.travel_option and seats > self.travel_option.available_seats:
            raise ValidationError(f'Only {self.travel_option.available_seats} seats are available.')
        return seats
    
    def clean_passenger_names(self):
        names = self.cleaned_data['passenger_names']
        name_list = [name.strip() for name in names.split('\\n') if name.strip()]
        
        if len(name_list) != self.cleaned_data.get('number_of_seats', 0):
            raise ValidationError('Number of passenger names must match number of seats.')
        
        return name_list

class TravelOptionForm(forms.ModelForm):
    class Meta:
        model = TravelOption
        fields = ['travel_type', 'source', 'destination', 'departure_datetime', 
                 'arrival_datetime', 'price', 'available_seats', 'total_seats']
        widgets = {
            'departure_datetime': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'arrival_datetime': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        departure = cleaned_data.get('departure_datetime')
        arrival = cleaned_data.get('arrival_datetime')
        available_seats = cleaned_data.get('available_seats')
        total_seats = cleaned_data.get('total_seats')
        
        if departure and arrival and arrival <= departure:
            raise ValidationError('Arrival time must be after departure time.')
        
        if available_seats and total_seats and available_seats > total_seats:
            raise ValidationError('Available seats cannot exceed total seats.')
        
        return cleaned_data
