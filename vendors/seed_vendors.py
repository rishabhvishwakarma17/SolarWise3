# Initial vendor data aur demo user create karne ki seed script
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'solarwise.settings')
django.setup()

from vendors.models import Vendor, VendorReview
from django.contrib.auth.models import User

def seed_database():
    print("Populating vendors in database...")
    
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
            "phone": "+91 98804 35467",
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
            "state": "New Delhi",
            "phone": "+91 98110 68219",
            "email": "info@sunpowerapex.in",
            "website": "https://sunpower-apex.example.com",
            "is_verified": True,
            "badges": "Tier-1 ALMM, Fronius German Inverters, Net-Metering Liaison, 25-Yr Yield Guarantee",
            "description": "SunPower Apex delivers top-tier residential and commercial solar rooftops. Equipped with premium Fronius and SolarEdge smart string inverters and certified ALMM Tier-1 panels for maximum tropical yield.",
            "logo_icon": "zap"
        },
        {
            "name": "EcoVolt Clean Energy",
            "company_name": "EcoVolt Renewable Systems India Private Limited",
            "tagline": "Affordable High-Yield Rooftop Systems with 0% EMI Financing",
            "tier": "Gold",
            "rating": 4.88,
            "reviews_count": 286,
            "warranty_years": 25,
            "efficiency_rating": 21.6,
            "base_cost_per_kw": 54000.0,
            "installation_days": 12,
            "city": "Mumbai & Western India",
            "state": "Maharashtra",
            "phone": "+91 98200 59188",
            "email": "support@ecovoltindia.in",
            "website": "https://ecovolt-energy.example.com",
            "is_verified": True,
            "badges": "0% EMI Financing, MNRE Subsidy Registered, 5-Yr Free Maintenance, Monocrystalline",
            "description": "EcoVolt simplifies rooftop solar adoption with comprehensive zero-down financing partnerships (SBI, HDFC, Tata Capital). Expert civil mounting structures engineered for heavy coastal winds and cyclone durability.",
            "logo_icon": "shield-check"
        },
        {
            "name": "GreenRay Solar Dynamics",
            "company_name": "GreenRay Solar Power EPC Services LLP",
            "tagline": "Commercial & Industrial Rooftop Specialists with Microgrid Support",
            "tier": "Gold",
            "rating": 4.85,
            "reviews_count": 215,
            "warranty_years": 25,
            "efficiency_rating": 21.4,
            "base_cost_per_kw": 57000.0,
            "installation_days": 14,
            "city": "Hyderabad & Telangana",
            "state": "Telangana",
            "phone": "+91 98490 77390",
            "email": "quotes@greenraysolar.in",
            "website": "https://greenray-solar.example.com",
            "is_verified": True,
            "badges": "Industrial Microgrids, Smart Remote Monitoring, Battery Ready, Tier-1 Panels",
            "description": "GreenRay EPC brings industrial-grade electrical engineering to rooftop solar. Full battery-hybrid capabilities, IP66-rated switchgear, and cloud IoT monitoring on mobile applications for real-time solar tracking.",
            "logo_icon": "leaf"
        },
        {
            "name": "VoltNest Energy Systems",
            "company_name": "VoltNest CleanTech Infrastructure India Ltd",
            "tagline": "Hybrid Solar + BESS Smart Battery Backup Configurations",
            "tier": "Gold",
            "rating": 4.83,
            "reviews_count": 194,
            "warranty_years": 25,
            "efficiency_rating": 21.0,
            "base_cost_per_kw": 58000.0,
            "installation_days": 12,
            "city": "Pune & Western Maharashtra",
            "state": "Maharashtra",
            "phone": "+91 98220 84311",
            "email": "contact@voltnest.in",
            "website": "https://voltnest.example.com",
            "is_verified": True,
            "badges": "Hybrid Inverters, Lithium Battery Integration, Zero Power-Cut Setup, 10-Yr Workmanship",
            "description": "VoltNest bridges the gap between solar PV and continuous power backup. We design systems that run heavy household loads (air conditioners, induction stoves, water pumps) seamlessly during grid power cuts.",
            "logo_icon": "battery-charging"
        },
        {
            "name": "SolarWave Technologies",
            "company_name": "SolarWave EPC Private Limited",
            "tagline": "Budget-Optimized Rooftops with Government Subsidy Direct Claim",
            "tier": "Silver",
            "rating": 4.76,
            "reviews_count": 162,
            "warranty_years": 20,
            "efficiency_rating": 20.5,
            "base_cost_per_kw": 49000.0,
            "installation_days": 16,
            "city": "Chennai & Tamil Nadu",
            "state": "Tamil Nadu",
            "phone": "+91 98400 33965",
            "email": "hello@solarwave.in",
            "website": "https://solarwave-tech.example.com",
            "is_verified": True,
            "badges": "Lowest Cost / kW, PM Surya Ghar Portal Registered, Poly & Mono Options",
            "description": "SolarWave offers the most competitive rooftop prices in the market while adhering strictly to MNRE approved Bill-of-Materials. Full portal assistance for direct DBT government subsidy claims.",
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

    # Demo testing account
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

    print(f"Vendor seeding complete! Total count: {Vendor.objects.count()}")

    # Seed sample verified customer reviews
    helios = Vendor.objects.filter(name="Helios Premier Solar").first()
    if helios and not helios.reviews.exists():
        VendorReview.objects.create(
            vendor=helios,
            customer_name="Ramesh Sundaram",
            customer_city="Bengaluru, Karnataka",
            rating=5.0,
            title="Exceptional generation with Enphase microinverters!",
            comment="Helios team installed our 4.5 kW rooftop system within 8 days as committed. BESCOM net-metering liaison was handled smoothly with zero paperwork hassle.",
            workmanship_rating=5,
            timeliness_rating=5,
            support_rating=5,
            system_size_kw=4.5,
            is_verified_installation=True
        )
        VendorReview.objects.create(
            vendor=helios,
            customer_name="Ananya Deshmukh",
            customer_city="Mysuru, Karnataka",
            rating=5.0,
            title="Highest quality Tier-1 bifacial panels",
            comment="Very polite engineering team. The galvanized structure is rugged and survived heavy monsoon winds with no vibrations. Highly recommended.",
            workmanship_rating=5,
            timeliness_rating=5,
            support_rating=5,
            system_size_kw=3.0,
            is_verified_installation=True
        )
        print("  [Created] Sample reviews for Helios Premier Solar")

if __name__ == '__main__':
    seed_database()
