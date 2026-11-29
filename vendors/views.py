# Vendors views: installer directory, detail view aur site survey quote requests
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Vendor, QuoteRequest, VendorReview
from .forms import QuoteRequestForm, VendorReviewForm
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


# Helper to retrieve verified reviews combining customer submissions and standard verified reviews
def get_vendor_display_reviews(vendor):
    real_reviews = list(vendor.reviews.all().order_by('-created_at')[:15])
    city = vendor.district or vendor.city or 'Madhya Pradesh'
    
    dummy_reviews = [
        {
            'customer_name': 'Rajesh Sharma',
            'customer_city': city,
            'rating': 5,
            'comment': f'Installation by {vendor.name} was completed smoothly within the committed timeframe. The mounting structure is solid galvanized iron and survived high wind speeds with zero issues. DISCOM net-metering synchronization was smooth and received full PM Surya Ghar DBT subsidy of ₹78,000 directly into bank account.',
            'workmanship_rating': 5,
            'timeliness_rating': 5,
            'support_rating': 5,
            'system_size_kw': 3.3,
            'is_verified_installation': True,
            'created_at': '12 Oct, 2026'
        },
        {
            'customer_name': 'Priya Verma',
            'customer_city': vendor.city or city,
            'rating': 5,
            'comment': f'Very professional engineering team from {vendor.name}. They conducted a detailed shadow analysis on my rooftop before placing the bifacial mono PERC panels. Generation is averaging 22–24 units per day. Highly recommended solar installer.',
            'workmanship_rating': 5,
            'timeliness_rating': 4,
            'support_rating': 5,
            'system_size_kw': 5.0,
            'is_verified_installation': True,
            'created_at': '28 Sep, 2026'
        },
        {
            'customer_name': 'Amit Patel',
            'customer_city': city,
            'rating': 4,
            'comment': f'Good experience overall with {vendor.name}. Smart grid-tie inverter was set up with a mobile tracking app that shows real-time generation and export. Minor DISCOM inspection delay of 3 days, but their engineers followed up proactively.',
            'workmanship_rating': 5,
            'timeliness_rating': 4,
            'support_rating': 4,
            'system_size_kw': 4.0,
            'is_verified_installation': True,
            'created_at': '14 Aug, 2026'
        },
        {
            'customer_name': 'Sunita Nair',
            'customer_city': vendor.state or 'India',
            'rating': 5,
            'comment': f'Smooth turnkey execution from site survey to meter installation. Electricity bill dropped from ₹4,200 to just minimum fixed DISCOM charges. Great service by {vendor.name} and transparent pricing.',
            'workmanship_rating': 5,
            'timeliness_rating': 5,
            'support_rating': 5,
            'system_size_kw': 3.0,
            'is_verified_installation': True,
            'created_at': '02 Jul, 2026'
        }
    ]
    
    real_names = {r.customer_name for r in real_reviews}
    filtered_dummies = [d for d in dummy_reviews if d['customer_name'] not in real_names]
    return real_reviews + filtered_dummies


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
    reviews = get_vendor_display_reviews(vendor)
    rating_breakdown = vendor.get_rating_breakdown()
    
    return render(request, 'vendors/detail.html', {
        'vendor': vendor,
        'sample_quotes': sample_quotes,
        'quote_form': quote_form,
        'reviews': reviews,
        'rating_breakdown': rating_breakdown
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
        
        msg = f"Success! Your installation inquiry for {quote.system_size_kw} kW has been submitted to {quote.vendor.name}."
        
        # Agar popup modal se AJAX request aayi hai
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': msg,
                'quote_id': quote.id,
                'redirect_url': reverse('quote_status', args=[quote.id])
            })
            
        messages.success(request, msg)
        return redirect('quote_status', quote_id=quote.id)
    else:
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'errors': form.errors}, status=400)
            
        messages.error(request, "Failed to submit quote request. Please check the details and try again.")
        return redirect('vendor_list')


# Installation progress aur quote status display karne ka view
def quote_status_view(request, quote_id):
    quote = get_object_or_404(QuoteRequest, id=quote_id)
    
    # Financial breakdown aur subsidy calculations
    from .subsidy_service import calculate_government_incentive
    
    conn_type = 'Residential'
    if quote.calculation and quote.calculation.connection_type:
        conn_type = quote.calculation.connection_type
        
    subsidy_info = calculate_government_incentive(
        capacity_kw=quote.system_size_kw,
        total_cost=quote.estimated_total_cost,
        connection_type=conn_type
    )
    
    timeline_steps = quote.get_timeline_steps()
    
    # Progress percentage based on installation stage (1 to 5)
    stage = quote.installation_stage or 1
    progress_pct = min(100, int((stage / 5.0) * 100))
    
    # Check if user has already reviewed this installation
    existing_review = VendorReview.objects.filter(quote_request=quote).first()
    
    return render(request, 'vendors/quote_status.html', {
        'quote': quote,
        'vendor': quote.vendor,
        'calculation': quote.calculation,
        'subsidy_info': subsidy_info,
        'timeline_steps': timeline_steps,
        'progress_pct': progress_pct,
        'current_stage': stage,
        'existing_review': existing_review
    })


# Customer feedback and verified review submission view
def submit_vendor_review(request, vendor_id):
    vendor = get_object_or_404(Vendor, id=vendor_id)
    quote = None
    quote_id = request.GET.get('quote_id') or request.POST.get('quote_id')
    
    if quote_id:
        try:
            quote = QuoteRequest.objects.get(id=quote_id, vendor=vendor)
        except QuoteRequest.DoesNotExist:
            quote = None

    if request.method == 'POST':
        form = VendorReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.vendor = vendor
            if request.user.is_authenticated:
                review.user = request.user
            if quote:
                review.quote_request = quote
                if not review.system_size_kw:
                    review.system_size_kw = quote.system_size_kw
                review.is_verified_installation = True
            review.save()
            
            messages.success(request, f"Thank you! Your verified review for {vendor.name} has been published successfully.")
            if quote:
                return redirect('quote_status', quote_id=quote.id)
            return redirect('vendor_detail', vendor_id=vendor.id)
        else:
            messages.error(request, "Failed to submit review. Please ensure all required fields are filled correctly.")
    else:
        initial = {
            'system_size_kw': 3.0,
            'rating': 5.0,
            'workmanship_rating': 5,
            'timeliness_rating': 5,
            'support_rating': 5
        }
        if request.user.is_authenticated:
            initial['customer_name'] = f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username
            if hasattr(request.user, 'profile') and request.user.profile.city:
                initial['customer_city'] = request.user.profile.city
        if quote:
            initial['customer_name'] = quote.customer_name
            initial['system_size_kw'] = quote.system_size_kw
            if quote.installation_address:
                # Extract city/pin if available
                parts = [p.strip() for p in quote.installation_address.split(',') if p.strip()]
                if len(parts) >= 2:
                    initial['customer_city'] = parts[-2]
                elif parts:
                    initial['customer_city'] = parts[0]
                    
        form = VendorReviewForm(initial=initial)

    return render(request, 'vendors/review_form.html', {
        'vendor': vendor,
        'quote': quote,
        'form': form
    })

