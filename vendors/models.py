from django.db import models
from django.contrib.auth.models import User
from calculator.models import SolarCalculation
from django.core.validators import MinValueValidator, MaxValueValidator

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
    
    # Contact details & location
    city = models.CharField(max_length=100, default="Metropolitan Area")
    district = models.CharField(max_length=100, blank=True, default="", verbose_name="District", db_index=True)
    state = models.CharField(max_length=100, default="National", verbose_name="State", db_index=True)
    phone = models.CharField(max_length=50, default="+91 9876543210")
    email = models.EmailField(default="contact@solarvendor.com")
    website = models.URLField(blank=True, default="https://example.com")
    address = models.TextField(blank=True, default="", verbose_name="Registered Office / Service Address")

    # PM Surya Ghar & installation volume metrics
    vendor_registration_id = models.CharField(max_length=100, blank=True, default="", verbose_name="Official Vendor ID")
    installation_count = models.IntegerField(default=0, verbose_name="Verified Installations Count")
    installed_capacity_kw = models.FloatField(default=0.0, verbose_name="Total Installed Capacity (kW)")
    brands_offered = models.CharField(max_length=255, blank=True, default="", verbose_name="Authorized Brands / Hardware")
    source_mode = models.CharField(
        max_length=50, 
        default="general_mock",
        choices=[
            ('official_pm_surya_ghar', 'PM Surya Ghar Registered Vendor'),
            ('general_mock', 'General Partner Installer')
        ],
        verbose_name="Data Source Mode"
    )
    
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

    @property
    def formatted_phone(self):
        import re
        raw = (self.phone or "").strip()
        if not raw:
            return ""
        cleaned = re.sub(r'[\s\-\(\)\.]', '', raw)
        
        if cleaned.startswith('1800'):
            digits = re.sub(r'\D', '', cleaned)
            if len(digits) >= 10:
                return f"{digits[:4]}-{digits[4:7]}-{digits[7:11]}"
            return raw

        digits = re.sub(r'\D', '', cleaned)
        if digits.startswith('91') and len(digits) == 12:
            digits = digits[2:]
        elif digits.startswith('0') and len(digits) == 11:
            digits = digits[1:]
        
        if len(digits) == 10:
            return f"+91 {digits[:5]} {digits[5:]}"
            
        return raw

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
            'district': self.district,
            'state': self.state,
            'address': self.address,
            'installation_count': self.installation_count,
            'installed_capacity_kw': self.installed_capacity_kw,
            'brands_offered': self.brands_offered,
            'source_mode': self.source_mode,
            'is_official_pm_vendor': (self.source_mode == 'official_pm_surya_ghar'),
            'subsidy_amount': gov_incentive['subsidy_amount'],
            'net_effective_cost': gov_incentive['net_effective_cost'],
            'gov_incentive': gov_incentive
        }

    def update_rating_metrics(self):
        """
        Dynamically recalculates vendor average rating and verified review count
        whenever a customer submits or updates a review.
        """
        from django.db.models import Avg
        stats = self.reviews.aggregate(avg_rating=Avg('rating'))
        avg = stats['avg_rating']
        if avg is not None:
            self.rating = round(avg, 2)
            self.reviews_count = self.reviews.count()
            self.save(update_fields=['rating', 'reviews_count'])

    def get_rating_breakdown(self):
        """
        Returns percentage breakdown for 5, 4, 3, 2, 1 star reviews for display.
        """
        total = self.reviews.count()
        if total == 0:
            return {
                5: {'count': 3, 'percent': 75.0},
                4: {'count': 1, 'percent': 25.0},
                3: {'count': 0, 'percent': 0.0},
                2: {'count': 0, 'percent': 0.0},
                1: {'count': 0, 'percent': 0.0},
            }
        breakdown = {}
        for star in range(5, 0, -1):
            # Include decimal ratings in ranges (e.g. 4.5-5.0 as 5-star)
            if star == 5:
                count = self.reviews.filter(rating__gte=4.5).count()
            elif star == 1:
                count = self.reviews.filter(rating__lt=1.5).count()
            else:
                count = self.reviews.filter(rating__gte=star - 0.5, rating__lt=star + 0.5).count()
            percent = round((count / total) * 100, 1)
            breakdown[star] = {'count': count, 'percent': percent}
        return breakdown


# Quote / site survey inquiry request model
class QuoteRequest(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Inquiry Received'),
        ('Reviewing', 'Vendor Reviewing'),
        ('Survey_Scheduled', 'Site Survey Scheduled'),
        ('Work_In_Progress', 'Installation in Progress'),
        ('Net_Metering', 'DISCOM Net-Metering'),
        ('Completed', 'Commissioned & Online'),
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
    installation_stage = models.IntegerField(default=1, verbose_name="Installation Progress Stage (1-5)")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Quote #{self.id} for {self.customer_name} -> {self.vendor.name} ({self.system_size_kw} kW)"

    def get_timeline_steps(self):
        """
        Returns structured 5-step lifecycle stages for rooftop solar in India:
        Step 1: Inquiry Submission & Technical Review
        Step 2: Technical Site Survey & Shadow Analysis
        Step 3: DISCOM Approval & Net-Metering Sanction
        Step 4: Procurement & Physical Mounting / Wiring
        Step 5: DISCOM Net-Meter Synchronization & Subsidy Disbursement
        """
        current_step = self.installation_stage or 1
        
        steps = [
            {
                'step_number': 1,
                'title': 'Inquiry & Technical Review',
                'description': f'Quote request received by {self.vendor.name}. Technical team is analyzing rooftop area and electrical parameters.',
                'eta': 'Day 1 - 2',
                'icon': '📝'
            },
            {
                'step_number': 2,
                'title': 'Site Survey & Feasibility Test',
                'description': f'A certified technician will visit {self.installation_address} to inspect shadow-free roof area, tilt angle, and load capacity.',
                'eta': 'Day 3 - 5',
                'icon': '📐'
            },
            {
                'step_number': 3,
                'title': 'DISCOM Net-Metering Application',
                'description': 'Submission of grid-interconnection feasibility application and structural approval to the local electricity distribution board.',
                'eta': 'Day 6 - 10',
                'icon': '🏛️'
            },
            {
                'step_number': 4,
                'title': 'Hardware Mounting & Installation',
                'description': 'Mounting Tier-1 solar modules, galvanized structure, smart inverter, earthing pits, and AC/DC protection units.',
                'eta': f'Day 11 - {self.vendor.installation_days or 14}',
                'icon': '⚡'
            },
            {
                'step_number': 5,
                'title': 'Net-Meter Synchronization & Subsidy Trigger',
                'description': 'DISCOM inspects the plant, installs bi-directional net meter, synchronizes with the grid, and initiates DBT subsidy.',
                'eta': 'Day 15 - 20',
                'icon': '✅'
            }
        ]

        for step in steps:
            num = step['step_number']
            if num < current_step:
                step['state'] = 'completed'
                step['badge_text'] = 'Completed'
            elif num == current_step:
                step['state'] = 'current'
                step['badge_text'] = 'In Progress'
            else:
                step['state'] = 'upcoming'
                step['badge_text'] = 'Upcoming'

        return steps


# Customer feedback and verified review model for solar vendors
class VendorReview(models.Model):
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='vendor_reviews')
    quote_request = models.ForeignKey(QuoteRequest, on_delete=models.SET_NULL, null=True, blank=True, related_name='review')
    
    customer_name = models.CharField(max_length=150, verbose_name="Customer Name")
    customer_city = models.CharField(max_length=100, blank=True, default="", verbose_name="City / District")
    rating = models.FloatField(
        validators=[MinValueValidator(1.0), MaxValueValidator(5.0)],
        verbose_name="Overall Rating (1.0 to 5.0)"
    )
    title = models.CharField(max_length=180, blank=True, default="", verbose_name="Review Headline")
    comment = models.TextField(verbose_name="Detailed Feedback / Review")
    
    # Aspect-specific ratings (1 to 5)
    workmanship_rating = models.IntegerField(default=5, validators=[MinValueValidator(1), MaxValueValidator(5)], verbose_name="Workmanship & Hardware Quality")
    timeliness_rating = models.IntegerField(default=5, validators=[MinValueValidator(1), MaxValueValidator(5)], verbose_name="Punctuality & Timeline")
    support_rating = models.IntegerField(default=5, validators=[MinValueValidator(1), MaxValueValidator(5)], verbose_name="Net-Metering & Paperwork Assistance")
    
    system_size_kw = models.FloatField(default=3.0, verbose_name="Installed Capacity (kW)")
    is_verified_installation = models.BooleanField(default=True, verbose_name="Verified Installation Customer")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.customer_name}'s {self.rating}★ Review for {self.vendor.name}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Recalculate average rating and review count on vendor profile
        self.vendor.update_rating_metrics()

