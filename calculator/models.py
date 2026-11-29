from django.db import models
from django.contrib.auth.models import User

# Solar calculation model: user input aur ML prediction result save karne ke liye
class SolarCalculation(models.Model):
    CONNECTION_CHOICES = [
        ('Residential', 'Residential Home'),
        ('Commercial', 'Commercial / Office Building'),
    ]

    # Agar user login hai toh user se link karenge, nahi toh guest calculation
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='solar_calculations',
        null=True, 
        blank=True
    )
    
    # Input fields
    monthly_bill_amount = models.FloatField(
        verbose_name="Monthly Bill Amount (₹)",
        help_text="Average monthly electricity bill in Indian Rupees (₹)."
    )
    monthly_consumption_kwh = models.FloatField(
        verbose_name="Monthly Consumption (kWh / Units)",
        help_text="Total electricity consumed per month in units (kWh)."
    )
    roof_area_sqft = models.FloatField(
        verbose_name="Available Rooftop Area (sq ft)",
        help_text="Shadow-free rooftop area available for solar panel installation."
    )
    sunlight_hours = models.FloatField(
        verbose_name="Average Daily Sunlight (Hours)",
        default=5.2,
        help_text="Average peak sun hours per day in the region."
    )
    connection_type = models.CharField(
        max_length=20,
        choices=CONNECTION_CHOICES,
        default='Residential',
        verbose_name="Connection Type"
    )
    state = models.CharField(
        max_length=100,
        default="Madhya Pradesh",
        verbose_name="State"
    )
    district = models.CharField(
        max_length=100,
        blank=True,
        default="",
        verbose_name="District"
    )
    occupants_count = models.IntegerField(
        default=4,
        verbose_name="Number of Occupants"
    )
    heavy_appliances_count = models.IntegerField(
        default=2,
        verbose_name="Heavy Appliances Count (ACs, EV, Geysers)"
    )

    # ML model aur engineering formulas se calculate hue results
    recommended_capacity_kw = models.FloatField(
        verbose_name="Recommended Solar Capacity (kW)"
    )
    annual_generation_kwh = models.FloatField(
        verbose_name="Estimated Annual Generation (kWh)"
    )
    estimated_panels_count = models.IntegerField(
        verbose_name="Estimated Panel Count (450W Panels)"
    )
    estimated_roof_usage_sqft = models.FloatField(
        verbose_name="Roof Area Required (sq ft)"
    )
    estimated_monthly_savings = models.FloatField(
        verbose_name="Estimated Monthly Savings"
    )
    co2_offset_tons_per_year = models.FloatField(
        verbose_name="Annual CO2 Offset (Tons)"
    )
    trees_planted_equivalent = models.IntegerField(
        verbose_name="Equivalent Trees Planted / Year"
    )
    
    # Bill document upload (agar user ne bill upload kiya ho)
    bill_document = models.FileField(
        upload_to='bills/',
        null=True,
        blank=True,
        verbose_name="Uploaded Electricity Bill"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        user_name = self.user.username if self.user else "Guest"
        return f"{user_name} - {self.recommended_capacity_kw} kW ({self.created_at.strftime('%Y-%m-%d %H:%M')})"

    @property
    def is_feasible(self):
        # Feasibility check: rooftop space aur bill amount ke criteria
        if self.roof_area_sqft < 40 or self.roof_area_sqft < self.estimated_roof_usage_sqft:
            return False
        if self.monthly_bill_amount < 150 or self.monthly_consumption_kwh < 30:
            return False
        return True

    @property
    def unfeasible_reasons(self):
        # Unfeasible hone par user ko clear reasons dikhane ke liye
        reasons = []
        if self.roof_area_sqft < 40:
            reasons.append({
                'title': 'Rooftop Area is Too Small',
                'detail': f'You entered {self.roof_area_sqft:.0f} sq ft. A single standard 450W solar panel (with aluminum mounting frame and safety maintenance walkway) requires at least 40 sq ft. Solar panels physically cannot fit on this roof.'
            })
        elif self.roof_area_sqft < self.estimated_roof_usage_sqft:
            reasons.append({
                'title': 'Rooftop Area Deficit',
                'detail': f'The minimum solar setup requires ~{self.estimated_roof_usage_sqft:.0f} sq ft of shadow-free rooftop, but your available space is only {self.roof_area_sqft:.0f} sq ft (shortfall of {self.estimated_roof_usage_sqft - self.roof_area_sqft:.0f} sq ft).'
            })

        if self.monthly_bill_amount < 150:
            reasons.append({
                'title': 'Monthly Electricity Bill is Too Low',
                'detail': f'Your monthly bill is ₹{self.monthly_bill_amount:.0f}. Grid-tied rooftop solar systems are designed to offset substantial energy tariffs. A bill below ₹150 usually covers only basic fixed meter rent, meaning solar installation will not yield return on investment.'
            })
        if self.monthly_consumption_kwh < 30:
            reasons.append({
                'title': 'Very Low Monthly Consumption',
                'detail': f'Your electricity consumption is only {self.monthly_consumption_kwh:.0f} units/month (less than 1 unit per day). DISCOM net-metering regulations generally do not permit or sanction on-grid solar plants for this minimal load.'
            })
        return reasons

    @property
    def remaining_roof_sqft(self):
        # Bachha hua rooftop space
        diff = self.roof_area_sqft - self.estimated_roof_usage_sqft
        return max(0.0, round(diff, 1))

    @property
    def roof_deficit_sqft(self):
        # Rooftop space ki kami
        if self.roof_area_sqft < self.estimated_roof_usage_sqft:
            return round(self.estimated_roof_usage_sqft - self.roof_area_sqft, 1)
        return 0.0

    @property
    def roof_utilization_pct(self):
        # Rooftop space ka percentage utilization
        if self.roof_area_sqft <= 0:
            return 100.0
        return round((self.estimated_roof_usage_sqft / self.roof_area_sqft) * 100, 1)

