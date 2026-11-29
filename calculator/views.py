# Views for solar calculator, home page, bill parsing and results
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import SolarCalculation
from .forms import SolarCalculationForm, BillUploadForm
from .ml_service import predict_solar_system
from .bill_parser import parse_electricity_bill
from .india_locations import INDIA_STATES_AND_DISTRICTS
from vendors.models import Vendor
from vendors.forms import QuoteRequestForm

# Home / landing page render karne ke liye view
def home_view(request):
    # Top rated verified vendors display karenge landing page pe
    top_vendors = Vendor.objects.filter(is_verified=True).order_by('-rating')[:3]
    return render(request, 'calculator/home.html', {
        'top_vendors': top_vendors
    })


# Scientific methodology aur formulas explain karne ke liye info page
def how_it_works_view(request):
    return render(request, 'calculator/how_it_works.html')


# Main calculator view - manual form entry aur bill upload handle karta hai
def solar_calculator_view(request):
    if request.method == 'POST':
        form = SolarCalculationForm(request.POST, request.FILES)
        if form.is_valid():
            calc_instance = form.save(commit=False)
            
            # Agar user already logged in hai toh calculation uski ID se link kar do
            if request.user.is_authenticated:
                calc_instance.user = request.user
                
            # Form se input values nikal rahe hain ML prediction ke liye
            bill_amount = form.cleaned_data['monthly_bill_amount']
            consumption_kwh = form.cleaned_data['monthly_consumption_kwh']
            roof_area = form.cleaned_data['roof_area_sqft']
            sunlight_hrs = form.cleaned_data.get('sunlight_hours') or 5.2
            conn_type = form.cleaned_data['connection_type']
            occupants = form.cleaned_data.get('occupants_count') or 4
            heavy_apps = form.cleaned_data.get('heavy_appliances_count') or 0
            
            # State aur district location explicitly set kar rahe hain
            calc_instance.state = form.cleaned_data.get('state') or 'Madhya Pradesh'
            calc_instance.district = form.cleaned_data.get('district') or ''
            
            # Model prediction aur solar calculation ka logic call kiya
            ml_results = predict_solar_system(
                monthly_bill_amount=bill_amount,
                monthly_consumption_kwh=consumption_kwh,
                roof_area_sqft=roof_area,
                sunlight_hours=sunlight_hrs,
                connection_type=conn_type,
                occupants_count=occupants,
                heavy_appliances_count=heavy_apps
            )
            
            # Calculated values model me populate kar rahe hain
            calc_instance.recommended_capacity_kw = ml_results['recommended_capacity_kw']
            calc_instance.annual_generation_kwh = ml_results['annual_generation_kwh']
            calc_instance.estimated_panels_count = ml_results['estimated_panels_count']
            calc_instance.estimated_roof_usage_sqft = ml_results['estimated_roof_usage_sqft']
            calc_instance.estimated_monthly_savings = ml_results['estimated_monthly_savings']
            calc_instance.co2_offset_tons_per_year = ml_results['co2_offset_tons_per_year']
            calc_instance.trees_planted_equivalent = ml_results['trees_planted_equivalent']
            
            # Database me save karke result page pe bhej do
            calc_instance.save()
            
            if calc_instance.is_feasible:
                messages.success(request, f"Calculation complete! Recommended capacity: {calc_instance.recommended_capacity_kw} kW")
            else:
                messages.warning(request, "Feasibility Alert: Your property does not meet the minimum requirements for solar installation. Please review the detailed constraints below.")
            return redirect('calculation_result', calculation_id=calc_instance.id)
        else:
            messages.error(request, "Please correct the highlighted errors in the form below.")
    else:
        # Default initial data - fields blank rahenge (no pre-filled numbers or dropdown selections)
        initial_data = {}
        # Agar URL params me values aayi hain toh prefill karenge
        if 'bill' in request.GET:
            try:
                initial_data['monthly_bill_amount'] = float(request.GET['bill'])
            except ValueError:
                pass
        if 'consumption' in request.GET:
            try:
                initial_data['monthly_consumption_kwh'] = float(request.GET['consumption'])
            except ValueError:
                pass
        if 'roof' in request.GET:
            try:
                initial_data['roof_area_sqft'] = float(request.GET['roof'])
            except ValueError:
                pass
        if 'state' in request.GET:
            initial_data['state'] = request.GET['state']
        if 'district' in request.GET:
            initial_data['district'] = request.GET['district']
                
        form = SolarCalculationForm(initial=initial_data)

    upload_form = BillUploadForm()
    return render(request, 'calculator/estimate.html', {
        'form': form,
        'upload_form': upload_form,
        'state_districts_json': json.dumps(INDIA_STATES_AND_DISTRICTS)
    })


# AJAX endpoint - bill upload hone par background me parse karke JSON bhejta hai
@require_POST
def parse_bill_ajax_view(request):
    if 'bill_file' not in request.FILES:
        return JsonResponse({'success': False, 'message': 'No file uploaded.'}, status=400)
        
    uploaded_file = request.FILES['bill_file']
    # Parser call kiya jo units aur amount nikalta hai
    parsed_result = parse_electricity_bill(uploaded_file)
    
    return JsonResponse(parsed_result)


# Calculation result page jahan ML outputs aur vendor comparison dikhte hain
def calculation_result_view(request, calculation_id):
    calculation = get_object_or_404(SolarCalculation, id=calculation_id)
    
    # State aur district ke basis pe vendors fetch karenge
    calc_state = (calculation.state or 'Madhya Pradesh').strip()
    calc_district = (calculation.district or '').strip()

    # Agar Madhya Pradesh aur valid district select kiya hai, toh real PM Surya Ghar vendors query karenge
    is_pm_official = False
    vendor_records = []
    
    if calc_state.lower() == 'madhya pradesh' and calc_district:
        # Match for MP district (case-insensitive)
        district_vendors = Vendor.objects.filter(
            state__iexact='Madhya Pradesh',
            district__iexact=calc_district,
            source_mode='official_pm_surya_ghar',
            is_verified=True
        ).order_by('-installation_count')
        
        if district_vendors.exists():
            vendor_records = list(district_vendors)
            is_pm_official = True

    # Fallback to general mock vendors if not MP or district has no specific official records
    if not vendor_records:
        vendor_records = list(Vendor.objects.filter(
            source_mode='general_mock',
            is_verified=True
        ).order_by('-rating'))
        
        # Agar general mock vendors bhi empty hon toh koi bhi verified vendors
        if not vendor_records:
            vendor_records = list(Vendor.objects.filter(is_verified=True).order_by('-rating')[:6])
    
    from vendors.subsidy_service import calculate_government_incentive
    
    # Har vendor ka customized pricing, generation aur govt subsidy calculate kar rahe hain
    vendor_quotes = []
    for vendor in vendor_records:
        quote = vendor.calculate_custom_quote(
            capacity_kw=calculation.recommended_capacity_kw,
            sunlight_hours=calculation.sunlight_hours,
            monthly_bill=calculation.monthly_bill_amount,
            connection_type=calculation.connection_type
        )
        quote['vendor_obj'] = vendor
        vendor_quotes.append(quote)
        
    # User ke property connection type ke according government subsidy summary
    avg_cost = (calculation.recommended_capacity_kw * 58000.0) if calculation.recommended_capacity_kw else 0.0
    govt_incentive_info = calculate_government_incentive(
        capacity_kw=calculation.recommended_capacity_kw,
        total_cost=avg_cost,
        connection_type=calculation.connection_type
    )
        
    # Vendor cards sort karne ka logic (rating, cost, speed, ya verified installation volume)
    sort_by = request.GET.get('sort', 'default')
    if sort_by == 'cost_asc':
        vendor_quotes.sort(key=lambda x: x['total_cost'])
    elif sort_by == 'time_asc':
        vendor_quotes.sort(key=lambda x: x['installation_time_days'])
    elif sort_by == 'rating_desc':
        vendor_quotes.sort(key=lambda x: x['rating'], reverse=True)
    elif sort_by == 'installs_desc':
        vendor_quotes.sort(key=lambda x: x.get('installation_count', 0), reverse=True)
    else: # Default
        if is_pm_official:
            vendor_quotes.sort(key=lambda x: x.get('installation_count', 0), reverse=True)
        else:
            vendor_quotes.sort(key=lambda x: x['rating'], reverse=True)
        
    # Agar user logged in hai toh quote request modal me name/email pehle se bhar denge
    initial_quote_data = {
        'calculation': calculation.id,
        'system_size_kw': calculation.recommended_capacity_kw,
    }
    if request.user.is_authenticated:
        initial_quote_data['customer_name'] = f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username
        initial_quote_data['customer_email'] = request.user.email
        if hasattr(request.user, 'profile'):
            initial_quote_data['customer_phone'] = request.user.profile.phone or ''
            initial_quote_data['installation_address'] = request.user.profile.address or ''
            
    quote_form = QuoteRequestForm(initial=initial_quote_data)
    
    context = {
        'calculation': calculation,
        'vendor_quotes': vendor_quotes,
        'govt_incentive_info': govt_incentive_info,
        'quote_form': quote_form,
        'sort_by': sort_by,
        'is_pm_official': is_pm_official,
        'selected_state': calc_state,
        'selected_district': calc_district,
    }
    return render(request, 'calculator/result.html', context)
