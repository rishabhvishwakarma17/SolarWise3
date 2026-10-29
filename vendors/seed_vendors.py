import os
import sys

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'solarwise.settings')
django.setup()

from vendors.models import Vendor
from django.contrib.auth.models import User

def seed_database():
    print("Seeding initial solar vendors for Indian market...")
    
    vendors_data = [
        {
            "name": "Helios Premier Solar",
            "company_name": "Helios Premier Solar Technologies India Pvt Ltd",
            "tagline": "Ultra-High Efficiency Tier-1 N-Type Monocrystalline Systems",
            "tier": "Platinum",
            "rating": 4.98,
            "reviews_count": 420,
            "warranty_years": 30,
            "efficiency_rating": 22.8,
            "base_cost_per_kw": 65000.0,
            "installation_days": 8,
            "city": "Bengaluru & South India",
            "state": "Karnataka",
            "phone": "+91 (080) 435-4671",
            "email": "install@heliossolar.in",
            "website": "https://helios-solar.example.com",
            "is_verified": True,
            "badges": "Platinum Partner, 30-Yr Warranty, Microinverters, Fastest 8-Day Install",
            "description": "Helios Premier is India's highest-rated rooftop solar installation partner. We specialize in sleek all-black N-Type bifacial solar modules with Enphase microinverter architecture. Fully licensed, bonded, with dedicated DISCOM net-metering dispatch.",
            "logo_icon": "sun"
        },
        {
            "name": "SunPower Apex Solutions",
            "company_name": "SunPower Apex Clean Energy Solutions Ltd",
            "tagline": "German Inverter Technology & Certified ALMM Solar Panels",
            "tier": "Platinum",
            "rating": 4.94,
            "reviews_count": 348,
            "warranty_years": 25,
            "efficiency_rating": 22.2,
            "base_cost_per_kw": 60000.0,
            "installation_days": 10,
            "city": "Delhi NCR & North India",
            "state": "Delhi NCR",
            "phone": "+91 (011) 786-2739",
            "email": "quotes@sunpowerapex.in",
            "website": "https://sunpowerapex.example.com",
            "is_verified": True,
            "badges": "Tier-1 ALMM, Fronius Inverters, Net-Metering Included, 25-Yr Performance",
            "description": "With over 5,000 successful residential and commercial solar installations, SunPower Apex provides end-to-end engineering, procurement, liaisoning with state DISCOMs, and 24/7 telemetry monitoring.",
            "logo_icon": "zap"
        },
        {
            "name": "EcoVolt Clean Energy",
            "company_name": "EcoVolt Renewable Power Systems Pvt Ltd",
            "tagline": "Best Value Clean Energy with PM Surya Ghar Subsidy Support",
            "tier": "Gold",
            "rating": 4.88,
            "reviews_count": 275,
            "warranty_years": 25,
            "efficiency_rating": 21.4,
            "base_cost_per_kw": 54000.0,
            "installation_days": 12,
            "city": "Ahmedabad & Western India",
            "state": "Gujarat",
            "phone": "1800-326-8658",
            "email": "hello@ecovoltclean.in",
            "website": "https://ecovolt.example.com",
            "is_verified": True,
            "badges": "Best Value Pick, PM Surya Ghar Approved, Tier-1 Panels, Free 5-Yr Maintenance",
            "description": "EcoVolt combines top-tier components with affordable pricing and zero-down financing options. Enjoy seamless grid integration and comprehensive maintenance packages for uninterrupted green savings.",
            "logo_icon": "battery-charging"
        },
        {
            "name": "GreenRay Solar Dynamics",
            "company_name": "GreenRay Sustainable Energy India Corp",
            "tagline": "Engineered for Extreme Weather & High Heat Tolerance",
            "tier": "Gold",
            "rating": 4.85,
            "reviews_count": 192,
            "warranty_years": 25,
            "efficiency_rating": 21.0,
            "base_cost_per_kw": 57000.0,
            "installation_days": 14,
            "city": "Mumbai & Pune Region",
            "state": "Maharashtra",
            "phone": "+91 (022) 473-3672",
            "email": "support@greenraysolar.in",
            "website": "https://greenraysolar.example.com",
            "is_verified": True,
            "badges": "High Heat Resilient, Cyclone Resistant Mounting, Smart App Monitoring",
            "description": "Engineered with anti-reflective glass and corrosion-proof anodized aluminum structures. Ideal for both coastal and desert conditions. Includes remote performance tracking via mobile app.",
            "logo_icon": "shield-check"
        },
        {
            "name": "VoltNest Energy Systems",
            "company_name": "VoltNest Smart Power Solutions",
            "tagline": "Smart Hybrid Systems: Solar + Home Battery Backup Ready",
            "tier": "Gold",
            "rating": 4.83,
            "reviews_count": 156,
            "warranty_years": 25,
            "efficiency_rating": 21.2,
            "base_cost_per_kw": 58000.0,
            "installation_days": 13,
            "city": "Chennai & Hyderabad Hubs",
            "state": "Tamil Nadu",
            "phone": "1800-865-8637",
            "email": "contact@voltnestenergy.in",
            "website": "https://voltnest.example.com",
            "is_verified": True,
            "badges": "Battery-Ready, Hybrid Inverters, Smart Home Automation, Fast Permits",
            "description": "VoltNest specializes in modern hybrid solar installations compatible with home battery backup systems, giving you energy independence even during utility power outages.",
            "logo_icon": "cpu"
        },
        {
            "name": "SolarWave Technologies",
            "company_name": "SolarWave Economy Power Systems Pvt Ltd",
            "tagline": "Maximum Savings on a Budget with Certified Quality",
            "tier": "Silver",
            "rating": 4.76,
            "reviews_count": 118,
            "warranty_years": 20,
            "efficiency_rating": 20.4,
            "base_cost_per_kw": 49000.0,
            "installation_days": 16,
            "city": "Pan-India Tier-2/3 Cities",
            "state": "National",
            "phone": "1800-765-2792",
            "email": "info@solarwavetech.in",
            "website": "https://solarwavetech.example.com",
            "is_verified": True,
            "badges": "Budget Friendly, Certified Components, Fast Paperwork, Free Site Visit",
            "description": "SolarWave offers honest, straightforward solar rooftop systems tailored to residential budget constraints. Certified components ensure safe, reliable green power generation for decades.",
            "logo_icon": "award"
        }
    ]

    for item in vendors_data:
        vendor, created = Vendor.objects.update_or_create(
            name=item['name'],
            defaults=item
        )
        action = "Created" if created else "Updated"
        print(f"  [{action}] {vendor.name} - Rating: {vendor.rating} | Rs. {vendor.base_cost_per_kw:,.0f}/kW")

    # Create demo user for testing if doesn't exist
    if not User.objects.filter(username="demouser").exists():
        demo_user = User.objects.create_user(
            username="demouser",
            email="demouser@example.com",
            password="SolarPassword123!"
        )
        demo_user.first_name = "Piyush"
        demo_user.last_name = "Sharma"
        demo_user.save()
        print("  [Created] Demo user: demouser / SolarPassword123!")
    else:
        print("  [Exists] Demo user: demouser")

    print(f"Seeding completed! Total vendors in DB: {Vendor.objects.count()}")

if __name__ == '__main__':
    seed_database()
