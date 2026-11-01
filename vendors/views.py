# Vendors views: installer directory, detail view aur site survey quote requests
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Vendor, QuoteRequest
from .forms import QuoteRequestForm
from calculator.models import SolarCalculation

# Solar vendors list display aur search/filter karne ka view
def vendor_list_view(request):
    vendors = Vendor.objects.filter(is_verified=True)
    
    # Tier ke according filter (Platinum, Gold, Silver)
    tier_filter = request.GET.get('tier')
    if tier_filter in ['Platinum', 'Gold', 'Silver']:
        vendors = vendors.filter(tier=tier_filter)
        
    # Search bar query (vendor name ya city match karna)
    query = request.GET.get('q')
    if query:
        vendors = vendors.filter(name__icontains=query) | vendors.filter(city__icontains=query)
        
    # Sorting options (price, speed, rating)
    sort_by = request.GET.get('sort', 'rating')
    if sort_by == 'cost_low':
        vendors = vendors.order_by('base_cost_per_kw')
    elif sort_by == 'cost_high':
        vendors = vendors.order_by('-base_cost_per_kw')
    elif sort_by == 'speed':
        vendors = vendors.order_by('installation_days')
    else: # Default: sabse achhi rating pehle
        vendors = vendors.order_by('-rating')
        
    return render(request, 'vendors/list.html', {
        'vendors': vendors,
        'current_tier': tier_filter or 'All',
        'current_sort': sort_by,
        'query': query or ''
    })


# Single vendor company profile aur sample packages dikhane ka view
def vendor_detail_view(request, vendor_id):
    vendor = get_object_or_404(Vendor, id=vendor_id)
    
    # Common system sizes ke pricing sample table ke liye calculate kiye
    sample_sizes = [3.0, 5.0, 7.5, 10.0]
    sample_quotes = [vendor.calculate_custom_quote(size) for size in sample_sizes]
    
    # Quote request form initialize kar rahe hain
    initial_data = {
        'vendor': vendor.id,
        'system_size_kw': 5.0,
        'estimated_total_cost': round(5.0 * vendor.base_cost_per_kw, 2)
    }
    if request.user.is_authenticated:
        initial_data['customer_name'] = f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username
        initial_data['customer_email'] = request.user.email
        if hasattr(request.user, 'profile'):
            initial_data['customer_phone'] = request.user.profile.phone or ''
            initial_data['installation_address'] = request.user.profile.address or ''

    quote_form = QuoteRequestForm(initial=initial_data)
    
    return render(request, 'vendors/detail.html', {
        'vendor': vendor,
        'sample_quotes': sample_quotes,
        'quote_form': quote_form
    })


# Customer quote request submit karne ka view (standard form & AJAX modal dono handle karta hai)
@require_POST
def request_quote_view(request):
    form = QuoteRequestForm(request.POST)
    if form.is_valid():
        quote = form.save(commit=False)
        
        # User logged in hai toh link kar do
        if request.user.is_authenticated:
            quote.user = request.user
            
        quote.save()
        
        msg = f"Success! Your quote request for {quote.system_size_kw} kW has been sent to {quote.vendor.name}. A technician will contact you shortly."
        
        # Agar popup modal se AJAX request aayi hai
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': msg,
                'quote_id': quote.id
            })
            
        messages.success(request, msg)
        
        # Calculation page se aaye the toh wahin wapas redirect
        if quote.calculation:
            return redirect('calculation_result', calculation_id=quote.calculation.id)
        return redirect('vendor_detail', vendor_id=quote.vendor.id)
    else:
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'errors': form.errors}, status=400)
            
        messages.error(request, "Failed to submit quote request. Please check the details and try again.")
        return redirect('vendor_list')
