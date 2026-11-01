# User authentication views (signup, login, logout, user dashboard)
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegistrationForm, UserLoginForm
from calculator.models import SolarCalculation
from vendors.models import QuoteRequest

# New user registration view
def user_signup_view(request):
    if request.user.is_authenticated:
        return redirect('user_dashboard')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            
            # Profile me phone aur city update kar rahe hain
            profile = user.profile
            profile.phone = form.cleaned_data.get('phone', '')
            profile.city = form.cleaned_data.get('city', '')
            profile.save()
            
            # Signup ke turant baad auto-login
            login(request, user)
            messages.success(request, f"Welcome to SolarWise, {user.first_name or user.username}!")
            return redirect('user_dashboard')
        else:
            messages.error(request, "Registration me kuch problem hui, details check karein.")
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/signup.html', {'form': form})


# Existing user login view
def user_login_view(request):
    if request.user.is_authenticated:
        return redirect('user_dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {user.first_name or user.username}!")
                next_url = request.GET.get('next') or 'user_dashboard'
                return redirect(next_url)
        messages.error(request, "Invalid username or password.")
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


# Logout view
def user_logout_view(request):
    logout(request)
    messages.info(request, "Successfully logged out.")
    return redirect('home')


# User profile dashboard - saved calculations aur quote requests dikhata hai
@login_required
def user_dashboard_view(request):
    calculations = SolarCalculation.objects.filter(user=request.user)
    quotes = QuoteRequest.objects.filter(user=request.user).select_related('vendor', 'calculation')
    
    # Cumulative stats calculate kar rahe hain dashboard summary cards ke liye
    total_calculations = calculations.count()
    total_potential_kw = sum(c.recommended_capacity_kw for c in calculations)
    total_potential_savings = sum(c.estimated_monthly_savings * 12 for c in calculations)
    total_co2_offset = sum(c.co2_offset_tons_per_year for c in calculations)
    
    context = {
        'calculations': calculations,
        'quotes': quotes,
        'total_calculations': total_calculations,
        'total_potential_kw': round(total_potential_kw, 1),
        'total_potential_savings': round(total_potential_savings, 2),
        'total_co2_offset': round(total_co2_offset, 2),
    }
    return render(request, 'accounts/dashboard.html', context)
