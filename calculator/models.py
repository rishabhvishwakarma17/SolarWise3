from django.db import models
from django.contrib.auth.models import User

class SolarCalculation(models.Model):
    """
    Model to store solar panel capacity estimations and electricity consumption details.
    Associated with a registered user if logged in, or stored as guest calculation.
    """
    CONNECTION_CHOICES = [
        ('Residential', 'Residential Home'),
        ('Commercial', 'Commercial / Office Building'),
    ]

    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='solar_calculations',
        null=True, 
        blank=True
    )
    
    # Input parameters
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
    occupants_count = models.IntegerField(
        default=4,
        verbose_name="Number of Occupants"
    )
    heavy_appliances_count = models.IntegerField(
        default=2,
        verbose_name="Heavy Appliances Count (ACs, EV, Geysers)"
    )

    # Machine Learning & Engineering Outputs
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
    
    # Optional uploaded bill file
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
