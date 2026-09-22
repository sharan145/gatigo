import json
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from .models import Booking, Destination

def search_flights_view(request):
    """Handles flight, hotel, train, or bus searching based on user inputs."""
    source_city = request.GET.get('from', '')
    dest_city = request.GET.get('to', '')
    departure_date = request.GET.get('date', '')
    
    results = Destination.objects.all()
    if source_city:
        results = results.filter(source__icontains=source_city)
    if dest_city:
        results = results.filter(destination__icontains=dest_city)

    context = {
        'results': results,
        'source_city': source_city,
        'dest_city': dest_city,
        'departure_date': departure_date,
    }
    return render(request, 'bookings/search_results.html', context)

@csrf_exempt
@login_required(login_url='login_view')
def save_booking(request):
    """API endpoint to handle modal booking submissions via fetch with 10% Member Discount. Requires login."""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            # Parse raw total and apply 10% member discount
            raw_total_str = str(data.get('total', '1000')).replace('₹', '').replace(',', '').strip()
            try:
                raw_total = float(raw_total_str)
            except ValueError:
                raw_total = 1000.0
                
            discounted_total = raw_total * 0.90

            booking = Booking.objects.create(
                user=request.user,
                service_type=data.get('service_type'),
                title=data.get('title'),
                description="Standard reservation (10% Member Discount Applied)",
                price=f"₹{discounted_total:.2f}", 
                user_email=data.get('passenger_email') or request.user.email,
                source=data.get('from_city'),    
                destination=data.get('to_city'),  
                date=data.get('travel_date'),    
                extra=", ".join(data.get('seats', [])) + " | Member Discount: 10% OFF"
            )
            return JsonResponse({'status': 'success', 'booking_id': booking.id, 'final_price': discounted_total})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'invalid method'}, status=405)

def home_view(request):
    """Renders the main landing home page (Visible to everyone)."""
    return render(request, 'bookings/home.html')

@login_required(login_url='login_view')
def index_view(request):
    """Renders the booking services page and handles form/modal bookings with 10% Member Discount. Requires login."""
    if request.method == 'POST':
        service_type = request.POST.get('service_type', 'flights')
        title = request.POST.get('title', 'General Booking')
        description = request.POST.get('description', 'Standard reservation with Member Discount')
        
        # Parse price string and apply 10% member discount
        raw_price_str = request.POST.get('price', '1000').replace('₹', '').replace(',', '').strip()
        try:
            raw_price = float(raw_price_str)
        except ValueError:
            raw_price = 1000.0
            
        discounted_price = raw_price * 0.90

        user_email = request.POST.get('user_email', request.user.email)
        source = request.POST.get('source', '')
        destination = request.POST.get('destination', '')
        date = request.POST.get('date', '')
        extra = request.POST.get('extra', '') + " (10% Member Discount Applied)"

        booking = Booking.objects.create(
            user=request.user,
            service_type=service_type,
            title=title,
            description=description,
            price=f"₹{discounted_price:.2f}",
            user_email=user_email,
            source=source,
            destination=destination,
            date=date,
            extra=extra
        )
        return redirect('success_view', booking_id=booking.id)

    destinations = Destination.objects.all()
    return render(request, 'bookings/index.html', {'destinations': destinations})

def about_view(request):
    """Renders the About Us page (Visible to everyone)."""
    return render(request, 'bookings/about.html')

def contact_view(request):
    """Renders the Contact Us page (Visible to everyone)."""
    return render(request, 'bookings/contact.html')

def success_view(request, booking_id):
    """Renders the success confirmation page after a booking is placed."""
    try:
        booking = Booking.objects.get(id=booking_id)
    except Booking.DoesNotExist:
        booking = None
    return render(request, 'bookings/success.html', {'booking': booking})

def signup_view(request):
    """Handles new user registration, mapping email inputs cleanly to username/email fields."""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            
            # If the user typed an email into the username field, clean it up
            if '@' in user.username:
                email_input = user.username
                user.email = email_input
                user.username = email_input.split('@')[0] # Takes prefix (e.g. 'januart' from 'januart@gmail.com')
            
            user.save()
            login(request, user)
            return redirect('index_view')
    else:
        form = UserCreationForm()
    return render(request, 'bookings/signup.html', {'form': form})

def login_view(request):
    """Handles existing user login."""
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('index_view')
    else:
        form = AuthenticationForm()
    return render(request, 'bookings/login.html', {'form': form})

def logout_view(request):
    """Logs the user out and redirects to home."""
    logout(request)
    return redirect('home_view')

@login_required(login_url='login_view')
def my_bookings_view(request):
    """Displays all past and active bookings made by the currently logged-in user."""
    user_bookings = Booking.objects.filter(user=request.user).order_by('-id')
    return render(request, 'bookings/my_bookings.html', {'bookings': user_bookings})