from django.db import models
from django.contrib.auth.models import User
from calculator.models import SolarCalculation

# Solar vendor profile model (installer company information and metrics)
class Vendor(models.Model):
    TIER_CHOICES = [
        ('Platinum', 'Platinum Partner (Top Rated)'),
        ('Gold', 'Gold Verified Partner'),
        ('Silver', 'Silver Certified Partner'),
    ]

    name = models.CharField(max_length=150, verbose_name="Vendor Name")
    company_name = models.CharField(max_length=200, verbose_name="Full Legal Company Name")
    tagline = models.CharField(max_length=255, verbose_name="Short Tagline / Specialty")
    tier = models.CharField(max_length=20, choices=TIER_CHOICES, default='Gold')
    
    # Rating aur efficiency metrics
    rating = models.FloatField(default=4.8, verbose_name="Customer Rating (out of 5.0)")
    reviews_count = models.IntegerField(default=120, verbose_name="Number of Verified Reviews")
    warranty_years = models.IntegerField(default=25, verbose_name="Performance Warranty (Years)")
    efficiency_rating = models.FloatField(default=21.2, verbose_name="Panel Efficiency (%)")
    
    # Cost per kW aur delivery time
    base_cost_per_kw = models.FloatField(
        default=58000.0,
        verbose_name="Turnkey Cost per kW (₹)",
        help_text="Includes Tier-1 panels, smart inverters, mounting structures, wiring & net-metering liaison."
    )
    installation_days = models.IntegerField(
        default=14,
        verbose_name="Standard Installation Time (Days)",
        help_text="Average days from site survey to commissioned system."
    )
    
    # Contact details
    city = models.CharField(max_length=100, default="Metropolitan Area")
    state = models.CharField(max_length=100, default="National")
    phone = models.CharField(max_length=30, default="+1 (800) 555-SOLAR")
    email = models.EmailField(default="contact@solarvendor.com")
    website = models.URLField(blank=True, default="https://example.com")
    
    # Badges aur details
    is_verified = models.BooleanField(default=True, verbose_name="Verified Solar Installer")
    badges = models.CharField(
        max_length=255,
        default="Tier-1 ALMM Panels, MNRE Approved, 25-Year Warranty, 0% EMI Options",
        help_text="Comma-separated highlight badges."
    )
    description = models.TextField(
        verbose_name="Company Overview & Certifications",
        help_text="Detailed description of installation services, past projects, and engineer credentials."
    )
    logo_icon = models.CharField(
        max_length=50, 
        default="solar-panel",
        help_text="FontAwesome or Lucide icon slug for vendor card display."
    )
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-rating', 'base_cost_per_kw']

    def __str__(self):
        return f"{self.name} ({self.rating}★ | ₹{self.base_cost_per_kw:,.0f}/kW)"

    def get_badge_list(self):
        # Template me badge tags iterate karne ke liye helper
        if not self.badges:
            return []
        return [b.strip() for b in self.badges.split(',') if b.strip()]

    def calculate_custom_quote(self, capacity_kw, sunlight_hours=5.2, monthly_bill=3500.0, connection_type="Residential"):
        # Particular recommended kW ke basis pe vendor ka custom quote calculate karna
        total_cost = round(capacity_kw * self.base_cost_per_kw, 2)
        
        # Generation formula: kW * peak sun hours * 365 * efficiency adjustment
        efficiency_factor = (self.efficiency_rating / 20.0)
        annual_gen = round(capacity_kw * sunlight_hours * 365 * 0.78 * efficiency_factor, 1)
        lifetime_gen = round(annual_gen * 25 * 0.90, 1) # 25 saal ka estimated generation
        
        # Bill savings calculation (approx 7.50 Rs per unit)
        annual_savings = round(min(monthly_bill * 12 * 0.90, annual_gen * 7.50), 2)
        
        # Indian Government Subsidy / Tax Incentive calculate kar rahe hain (PM Surya Ghar / Sec 32)
        from .subsidy_service import calculate_government_incentive
        gov_incentive = calculate_government_incentive(capacity_kw, total_cost, connection_type)
        
        # Payback period net out-of-pocket investment ke hisab se calculate kiya
        effective_investment = gov_incentive['net_effective_cost']
        payback_years = round(effective_investment / max(1000.0, annual_savings), 1)
        
        return {
            'vendor_id': self.id,
            'vendor_name': self.name,
            'rating': self.rating,
            'reviews_count': self.reviews_count,
            'tier': self.tier,
            'total_cost': total_cost,
            'cost_per_kw': self.base_cost_per_kw,
            'annual_generation_kwh': annual_gen,
            'lifetime_generation_kwh': lifetime_gen,
            'installation_time_days': self.installation_days,
            'installation_time_range': f"{self.installation_days}-{self.installation_days + 4} Days",
            'warranty_years': self.warranty_years,
            'annual_savings': annual_savings,
            'payback_years': payback_years,
            'badges': self.get_badge_list(),
            'subsidy_amount': gov_incentive['subsidy_amount'],
            'net_effective_cost': gov_incentive['net_effective_cost'],
            'gov_incentive': gov_incentive
        }


# Quote / site survey inquiry request model
class QuoteRequest(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Inquiry Received'),
        ('Reviewing', 'Vendor Reviewing'),
        ('Survey_Scheduled', 'Site Survey Scheduled'),
        ('Completed', 'Quote Finalized'),
    ]

    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE, related_name='quote_requests')
    calculation = models.ForeignKey(SolarCalculation, on_delete=models.SET_NULL, null=True, blank=True, related_name='quote_requests')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='quote_requests')
    
    # Customer details
    customer_name = models.CharField(max_length=120, verbose_name="Customer Full Name")
    customer_email = models.EmailField(verbose_name="Email Address")
    customer_phone = models.CharField(max_length=30, verbose_name="Contact Phone Number")
    installation_address = models.TextField(verbose_name="Property / Rooftop Address")
    
    # System size aur estimate
    system_size_kw = models.FloatField(verbose_name="Requested System Size (kW)")
    estimated_total_cost = models.FloatField(verbose_name="Estimated Turnkey Cost")
    notes = models.TextField(blank=True, verbose_name="Additional Requirements or Notes")
    
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Quote #{self.id} for {self.customer_name} -> {self.vendor.name} ({self.system_size_kw} kW)"
