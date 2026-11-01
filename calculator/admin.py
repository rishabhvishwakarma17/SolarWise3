from django.contrib import admin
from .models import SolarCalculation

# Admin panel me calculations check karne ke liye
@admin.register(SolarCalculation)
class SolarCalculationAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'recommended_capacity_kw', 'monthly_consumption_kwh', 'roof_area_sqft', 'created_at')
    list_filter = ('connection_type', 'created_at')
    search_fields = ('user__username',)
