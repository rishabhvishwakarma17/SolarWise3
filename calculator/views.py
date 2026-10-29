from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import SolarCalculation
from .forms import SolarCalculationForm, BillUploadForm
from .ml_service import predict_solar_system
from .bill_parser import parse_electricity_bill
from vendors.models import Vendor
from vendors.forms import QuoteRequestForm

def home_view(request):
    """
    Function: home_view
    Purpose: Renders the SolarWise homepage / landing portal.
    Features:
        - Highlights key benefits: AI capacity sizing, bill parsing, verified vendor quotes.
        - Provides interactive metric counters (CO2 offset, average savings).
        - Displays sample top-rated solar installers from SQLite database.
    Inputs:
        - request: HTTP request object
    Outputs:
        - Rendered 'calculator/home.html' template
    """
    top_vendors = Vendor.objects.filter(is_verified=True).order_by('-rating')[:3]
    return render(request, 'calculator/home.html', {
        'top_vendors': top_vendors
    })


def how_it_works_view(request):
    """
    Function: how_it_works_view
    Purpose: Explains the scientific and engineering methodology behind SolarWise.
    Features:
        - Details NREL PVWatts photovoltaic equations.
        - Outlines how the Random Forest ML model predicts optimal kW based on consumption patterns.
        - Explains rooftop area constraints and net-metering benefits.
    Inputs:
        - request: HTTP request object
    Outputs:
        - Rendered 'calculator/how_it_works.html' template
    """
    return render(request, 'calculator/how_it_works.html')


def solar_calculator_view(request):
    """
    Function: solar_calculator_view
    Purpose: Core calculator view handling both manual input and bill upload workflows.
    Logic:
        1. When HTTP GET:
           - Renders the interactive calculator page with two input methods:
             a) Quick Bill Upload tab (PDF/Image)
             b) Manual Energy Details entry tab
        2. When HTTP POST:
           - Validates the submitted form data.
           - Invokes the Machine Learning model service (`predict_solar_system`).
           - Saves the calculated parameters into SQLite (`SolarCalculation` model).
           - Associates calculation with the authenticated user if logged in.
           - Redirects to the calculation result page with customized vendor matches.
    Inputs:
        - request: HTTP request object containing form POST data or GET parameters
    Outputs:
        - Rendered calculator template on GET or invalid form
        - HTTP redirect to 'calculation_result' on successful estimation
    """
    if request.method == 'POST':
        form = SolarCalculationForm(request.POST, request.FILES)
        if form.is_valid():
            calc_instance = form.save(commit=False)
            
            # Associate with current user if logged in
            if request.user.is_authenticated:
                calc_instance.user = request.user
                
            # Extract inputs for Machine Learning inference
            bill_amount = form.cleaned_data['monthly_bill_amount']
            consumption_kwh = form.cleaned_data['monthly_consumption_kwh']
            roof_area = form.cleaned_data['roof_area_sqft']
            sunlight_hrs = form.cleaned_data['sunlight_hours'] or 5.2
            conn_type = form.cleaned_data['connection_type']
            occupants = form.cleaned_data['occupants_count'] or 4
            heavy_apps = form.cleaned_data['heavy_appliances_count'] or 2
            
            # Execute ML model prediction & engineering equations
            ml_results = predict_solar_system(
                monthly_bill_amount=bill_amount,
                monthly_consumption_kwh=consumption_kwh,
                roof_area_sqft=roof_area,
                sunlight_hours=sunlight_hrs,
                connection_type=conn_type,
                occupants_count=occupants,
                heavy_appliances_count=heavy_apps
            )
            
            # Populate calculated model fields
            calc_instance.recommended_capacity_kw = ml_results['recommended_capacity_kw']
            calc_instance.annual_generation_kwh = ml_results['annual_generation_kwh']
            calc_instance.estimated_panels_count = ml_results['estimated_panels_count']
            calc_instance.estimated_roof_usage_sqft = ml_results['estimated_roof_usage_sqft']
            calc_instance.estimated_monthly_savings = ml_results['estimated_monthly_savings']
            calc_instance.co2_offset_tons_per_year = ml_results['co2_offset_tons_per_year']
            calc_instance.trees_planted_equivalent = ml_results['trees_planted_equivalent']
            
            # Save record into SQLite database
            calc_instance.save()
            
            messages.success(request, f"Solar sizing calculation completed! Recommended capacity: {calc_instance.recommended_capacity_kw} kW")
            return redirect('calculation_result', calculation_id=calc_instance.id)
        else:
            messages.error(request, "Please correct the errors in the form below.")
    else:
        # Check if pre-filled data passed via query string (e.g. from quick estimate widget)
        initial_data = {
            'sunlight_hours': 5.2,
            'occupants_count': 4,
            'heavy_appliances_count': 2,
            'connection_type': 'Residential'
        }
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
                
        form = SolarCalculationForm(initial=initial_data)

    upload_form = BillUploadForm()
    return render(request, 'calculator/estimate.html', {
        'form': form,
        'upload_form': upload_form
    })


@require_POST
def parse_bill_ajax_view(request):
    """
    Function: parse_bill_ajax_view
    Purpose: Asynchronous AJAX endpoint to parse uploaded electricity bill files.
    Features:
        - Extracts Units (kWh), Bill amount, and Connection Type from PDF/image.
        - Returns structured JSON to the front-end so input fields are instantly auto-filled.
        - Provides immediate feedback without reloading the page.
    Inputs:
        - request.FILES['bill_file']: Uploaded PDF or image document
    Outputs:
        - JsonResponse containing extracted data or error description
    """
    if 'bill_file' not in request.FILES:
        return JsonResponse({'success': False, 'message': 'No file uploaded.'}, status=400)
        
    uploaded_file = request.FILES['bill_file']
    parsed_result = parse_electricity_bill(uploaded_file)
    
    return JsonResponse(parsed_result)


def calculation_result_view(request, calculation_id):
    """
    Function: calculation_result_view
    Purpose: Displays the comprehensive solar recommendation report and customized vendor comparison.
    Features:
        1. Sizing Report:
           - Recommended kW (ML model prediction).
           - Generation statistics (annual & lifetime kWh).
           - Financial breakdown (annual savings, payback period).
           - Environmental impact (CO2 offset, trees planted).
        2. Customized Vendor Matching:
           - Iterates over all active solar vendors in SQLite.
           - Calculates custom quote for each vendor based on the recommended kW:
             * Total Turnkey Cost
             * Total Electricity Generated
             * Total Time Taken to Install
             * Vendor Rating and Certifications
        3. Lead Submission Modal:
           - Prepares `QuoteRequestForm` allowing the user to request a quote from any vendor.
    Inputs:
        - request: HTTP request object
        - calculation_id: Primary key of the SolarCalculation in SQLite
    Outputs:
        - Rendered 'calculator/result.html' template
    """
    calculation = get_object_or_404(SolarCalculation, id=calculation_id)
    
    # Query all verified installation vendors
    all_vendors = Vendor.objects.filter(is_verified=True)
    
    # Generate tailored quotes for each vendor matching this specific calculation
    vendor_quotes = []
    for vendor in all_vendors:
        quote = vendor.calculate_custom_quote(
            capacity_kw=calculation.recommended_capacity_kw,
            sunlight_hours=calculation.sunlight_hours,
            monthly_bill=calculation.monthly_bill_amount
        )
        quote['vendor_obj'] = vendor
        vendor_quotes.append(quote)
        
    # Support sorting via query parameter: 'cost_asc', 'rating_desc', 'time_asc'
    sort_by = request.GET.get('sort', 'rating_desc')
    if sort_by == 'cost_asc':
        vendor_quotes.sort(key=lambda x: x['total_cost'])
    elif sort_by == 'time_asc':
        vendor_quotes.sort(key=lambda x: x['installation_time_days'])
    else: # Default highest rating first
        vendor_quotes.sort(key=lambda x: x['rating'], reverse=True)
        
    # Pre-fill QuoteRequestForm if user is authenticated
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
        'quote_form': quote_form,
        'sort_by': sort_by
    }
    return render(request, 'calculator/result.html', context)
