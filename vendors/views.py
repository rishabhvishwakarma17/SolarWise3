from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Vendor, QuoteRequest
from .forms import QuoteRequestForm
from calculator.models import SolarCalculation

def vendor_list_view(request):
    """
    Function: vendor_list_view
    Purpose: Displays the full public directory of certified solar panel installation vendors.
    Features:
        - Filtering by Tier (Platinum, Gold, Silver).
        - Sorting by Rating (highest first) or Turnkey Cost (lowest first).
        - Search by vendor name or city.
    Inputs:
        - request: HTTP request with optional GET filter parameters (tier, sort, q)
    Outputs:
        - Rendered 'vendors/list.html' template
    """
    vendors = Vendor.objects.filter(is_verified=True)
    
    # Filter by Tier
    tier_filter = request.GET.get('tier')
    if tier_filter in ['Platinum', 'Gold', 'Silver']:
        vendors = vendors.filter(tier=tier_filter)
        
    # Search query
    query = request.GET.get('q')
    if query:
        vendors = vendors.filter(name__icontains=query) | vendors.filter(city__icontains=query)
        
    # Sorting
    sort_by = request.GET.get('sort', 'rating')
    if sort_by == 'cost_low':
        vendors = vendors.order_by('base_cost_per_kw')
    elif sort_by == 'cost_high':
        vendors = vendors.order_by('-base_cost_per_kw')
    elif sort_by == 'speed':
        vendors = vendors.order_by('installation_days')
    else: # Default highest rating
        vendors = vendors.order_by('-rating')
        
    return render(request, 'vendors/list.html', {
        'vendors': vendors,
        'current_tier': tier_filter or 'All',
        'current_sort': sort_by,
        'query': query or ''
    })


def vendor_detail_view(request, vendor_id):
    """
    Function: vendor_detail_view
    Purpose: Displays the complete company profile of an individual solar contractor.
    Features:
        - Detailed technical specifications, warranties, and credentials.
        - Direct quote inquiry form pre-bound to this vendor.
        - Sample system pricing table (3 kW, 5 kW, 8 kW, 10 kW).
    Inputs:
        - request: HTTP request object
        - vendor_id: Primary key of Vendor
    Outputs:
        - Rendered 'vendors/detail.html' template
    """
    vendor = get_object_or_404(Vendor, id=vendor_id)
    
    # Calculate sample pricing tiers for common rooftop systems
    sample_sizes = [3.0, 5.0, 7.5, 10.0]
    sample_quotes = [vendor.calculate_custom_quote(size) for size in sample_sizes]
    
    # Initialize quote request form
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


@require_POST
def request_quote_view(request):
    """
    Function: request_quote_view
    Purpose: Processes solar installation quote and site survey requests from users.
    Features:
        - Validates contact details and system requirements.
        - Links the quote to the user account (if authenticated) and solar calculation.
        - Stores the lead in SQLite for vendor dispatch.
        - Supports both standard form submission and AJAX modal submission.
    Inputs:
        - request: POST request containing QuoteRequestForm data
    Outputs:
        - JsonResponse (if AJAX) or HTTP redirect with flash notification
    """
    form = QuoteRequestForm(request.POST)
    if form.is_valid():
        quote = form.save(commit=False)
        
        # Link user if logged in
        if request.user.is_authenticated:
            quote.user = request.user
            
        quote.save()
        
        msg = f"Success! Your quote request for {quote.system_size_kw} kW has been sent to {quote.vendor.name}. A certified technician will contact you within 24 hours."
        
        # Return JSON if requested via AJAX
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': msg,
                'quote_id': quote.id
            })
            
        messages.success(request, msg)
        
        # Redirect back to calculation result if calculation ID is present
        if quote.calculation:
            return redirect('calculation_result', calculation_id=quote.calculation.id)
        return redirect('vendor_detail', vendor_id=quote.vendor.id)
    else:
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'errors': form.errors}, status=400)
            
        messages.error(request, "Failed to submit quote request. Please check all required fields.")
        return redirect('vendor_list')
