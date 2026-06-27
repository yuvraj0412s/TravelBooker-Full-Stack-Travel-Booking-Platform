// Custom JavaScript for Travel Booking System

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Price calculation for booking form
    const seatsInput = document.querySelector('input[name="number_of_seats"]');
    if (seatsInput) {
        seatsInput.addEventListener('input', function() {
            updateTotalPrice();
        });
    }
    
    // Search form enhancements
    const searchForm = document.querySelector('form[method="get"]');
    if (searchForm) {
        const submitButton = searchForm.querySelector('button[type="submit"]');
        searchForm.addEventListener('submit', function() {
            if (submitButton) {
                submitButton.innerHTML = '<span class="loading"></span> Searching...';
                submitButton.disabled = true;
            }
        });
    }
    
    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert:not(.alert-important)');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
    
    // Booking form validation
    const bookingForm = document.querySelector('form[method="post"]');
    if (bookingForm && bookingForm.querySelector('textarea[name="passenger_names"]')) {
        const passengerNamesField = bookingForm.querySelector('textarea[name="passenger_names"]');
        const seatsField = bookingForm.querySelector('input[name="number_of_seats"]');
        
        function validatePassengerNames() {
            const seats = parseInt(seatsField.value) || 0;
            const names = passengerNamesField.value.split('\n').filter(name => name.trim());
            
            if (names.length !== seats && seats > 0) {
                passengerNamesField.setCustomValidity(`Please enter exactly ${seats} passenger name(s)`);
            } else {
                passengerNamesField.setCustomValidity('');
            }
        }
        
        seatsField.addEventListener('input', validatePassengerNames);
        passengerNamesField.addEventListener('input', validatePassengerNames);
    }
    
    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // Loading states for navigation links
    document.querySelectorAll('a.btn, .card a').forEach(link => {
        link.addEventListener('click', function() {
            if (!this.href.includes('#') && !this.target) {
                const originalText = this.innerHTML;
                this.innerHTML = '<span class="loading"></span> Loading...';
                this.style.pointerEvents = 'none';
                
                // Restore after 3 seconds in case of issues
                setTimeout(() => {
                    this.innerHTML = originalText;
                    this.style.pointerEvents = 'auto';
                }, 3000);
            }
        });
    });
});

// Price calculation function
function updateTotalPrice() {
    const seatsInput = document.querySelector('input[name="number_of_seats"]');
    const pricePerSeat = document.querySelector('[data-price-per-seat]');
    const totalPriceElement = document.querySelector('[data-total-price]');
    
    if (seatsInput && pricePerSeat && totalPriceElement) {
        const seats = parseInt(seatsInput.value) || 0;
        const price = parseFloat(pricePerSeat.dataset.pricePerSeat) || 0;
        const total = seats * price;
        
        totalPriceElement.textContent = total.toLocaleString('en-IN', {
            style: 'currency',
            currency: 'INR'
        });
    }
}

// Date picker enhancement
function enhanceDatePickers() {
    const dateInputs = document.querySelectorAll('input[type="date"]');
    const today = new Date().toISOString().split('T')[0];
    
    dateInputs.forEach(input => {
        input.setAttribute('min', today);
    });
}

// Call enhancement functions
enhanceDatePickers();

// Search suggestions (can be enhanced with actual API calls)
function initSearchSuggestions() {
    const cityInputs = document.querySelectorAll('input[name="source"], input[name="destination"]');
    const cities = ['Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Kolkata', 'Hyderabad', 'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow'];
    
    cityInputs.forEach(input => {
        input.addEventListener('input', function() {
            // This is a basic implementation - can be enhanced with a proper autocomplete library
            const value = this.value.toLowerCase();
            const suggestions = cities.filter(city => 
                city.toLowerCase().includes(value)
            );
            
            // Add visual feedback
            if (suggestions.length > 0 && value.length > 1) {
                this.style.borderColor = '#28a745';
            } else if (value.length > 1) {
                this.style.borderColor = '#dc3545';
            } else {
                this.style.borderColor = '#ced4da';
            }
        });
    });
}

initSearchSuggestions();
