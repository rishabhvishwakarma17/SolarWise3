from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegistrationForm, UserLoginForm
from calculator.models import SolarCalculation
from vendors.models import QuoteRequest

def user_signup_view(request):
    """
    Function: user_signup_view
    Purpose: Handles user account creation in SQLite database.
    Features:
        - Creates User record with securely hashed password using PBKDF2/SHA256.
        - Automatically creates associated UserProfile for phone and address.
        - Automatically logs in the new user and redirects to their dashboard.
    Inputs:
        - request: HTTP request (GET displays form, POST processes registration)
    Outputs:
        - Rendered 'accounts/signup.html' or redirect to 'user_dashboard'
    """
    if request.user.is_authenticated:
        return redirect('user_dashboard')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            
            # Update user profile with phone and city
            profile = user.profile
            profile.phone = form.cleaned_data.get('phone', '')
            profile.city = form.cleaned_data.get('city', '')
            profile.save()
            
            # Log the user in immediately
            login(request, user)
            messages.success(request, f"Welcome to SolarWise, {user.first_name or user.username}! Your account has been created.")
            return redirect('user_dashboard')
        else:
            messages.error(request, "Registration could not be completed. Please review errors below.")
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/signup.html', {'form': form})


def user_login_view(request):
    """
    Function: user_login_view
    Purpose: Authenticates user credentials against the SQLite database.
    Features:
        - Uses Django's secure authentication backend.
        - Supports redirect to 'next' destination after login.
    Inputs:
        - request: HTTP request (GET displays login form, POST validates credentials)
    Outputs:
        - Rendered 'accounts/login.html' or redirect to dashboard/target URL
    """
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
        messages.error(request, "Invalid username or password. Please try again.")
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def user_logout_view(request):
    """
    Function: user_logout_view
    Purpose: Terminates the current user session.
    Inputs:
        - request: HTTP request
    Outputs:
        - Redirects to home page with status message
    """
    logout(request)
    messages.info(request, "You have been securely logged out.")
    return redirect('home')


@login_required
def user_dashboard_view(request):
    """
    Function: user_dashboard_view
    Purpose: Private user dashboard displaying solar estimations and vendor quote history.
    Features:
        - Lists all past solar capacity estimations made by the user.
        - Displays status of all submitted vendor quote inquiries.
        - Computes aggregate solar potential: total kW analyzed, total annual savings potential.
    Inputs:
        - request: Authenticated HTTP request
    Outputs:
        - Rendered 'accounts/dashboard.html' template
    """
    calculations = SolarCalculation.objects.filter(user=request.user)
    quotes = QuoteRequest.objects.filter(user=request.user).select_related('vendor', 'calculation')
    
    # Compute aggregate stats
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
