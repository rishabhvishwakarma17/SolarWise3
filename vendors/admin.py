from django.contrib import admin
from .models import Vendor, QuoteRequest

# Admin panel me vendors aur quotes manage karne ke liye
@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = ('name', 'tier', 'rating', 'base_cost_per_kw', 'is_verified')
    list_filter = ('tier', 'is_verified')
    search_fields = ('name', 'city')

@admin.register(QuoteRequest)
class QuoteRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer_name', 'vendor', 'system_size_kw', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('customer_name', 'customer_email', 'vendor__name')
