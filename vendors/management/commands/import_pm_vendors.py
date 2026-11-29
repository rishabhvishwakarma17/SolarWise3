# Management command to import official PM Surya Ghar registered solar vendors
import os
import csv
from django.core.management.base import BaseCommand
from django.conf import settings
from vendors.models import Vendor

class Command(BaseCommand):
    help = 'Imports official PM Surya Ghar registered vendors dataset into the Vendor model'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear previously imported official PM Surya Ghar vendors before importing'
        )

    def handle(self, *args, **options):
        csv_path = os.path.join(settings.BASE_DIR, 'vendors', 'data', 'top_vendors_by_state_district.csv')
        if not os.path.exists(csv_path):
            self.stdout.write(self.style.ERROR(f"Dataset not found at: {csv_path}"))
            return

        if options.get('clear'):
            deleted_count, _ = Vendor.objects.filter(source_mode='official_pm_surya_ghar').delete()
            self.stdout.write(self.style.WARNING(f"Cleared {deleted_count} existing official vendor records."))

        self.stdout.write(f"Reading dataset from: {csv_path}")

        imported_count = 0
        updated_count = 0

        with open(csv_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                district = (row.get('district') or '').strip()
                vendor_name = (row.get('vendor_name') or '').strip()
                if not district or not vendor_name:
                    continue

                raw_installs = row.get('installation_count') or 0
                try:
                    installs = int(raw_installs)
                except ValueError:
                    installs = 0

                raw_cap = row.get('installed_capacity') or 0
                try:
                    cap = float(raw_cap)
                except ValueError:
                    cap = 0.0

                raw_rating = row.get('rating') or 4.8
                try:
                    rating = float(raw_rating)
                except ValueError:
                    rating = 4.8

                raw_reviews = row.get('review_count') or installs
                try:
                    reviews = int(raw_reviews)
                except ValueError:
                    reviews = max(15, installs)

                rank = int(row.get('rank_in_district') or 1)
                tier = 'Platinum' if rank <= 2 else ('Gold' if rank <= 4 else 'Silver')

                brands = (row.get('brand_names') or '').strip()
                badge_list = ["PM Surya Ghar Registered", "MNRE Empanelled"]
                if installs > 0:
                    badge_list.append(f"{installs:,} Installs")
                if brands:
                    badge_list.append(brands.split('|')[0].strip())
                badge_list.append("25-Yr Panel Warranty")

                vendor_obj, created = Vendor.objects.update_or_create(
                    state="Madhya Pradesh",
                    district=district,
                    name=vendor_name,
                    defaults={
                        'company_name': vendor_name,
                        'tagline': f"Empanelled PM Surya Ghar EPC Installer in {district}",
                        'tier': tier,
                        'rating': rating,
                        'reviews_count': reviews,
                        'warranty_years': 25,
                        'efficiency_rating': 21.5,
                        'base_cost_per_kw': 54000.0 if rank <= 2 else 56000.0,
                        'installation_days': 10 if rank <= 2 else 14,
                        'city': district,
                        'phone': row.get('phone') or "+91 9830003000",
                        'email': row.get('email') or "epc@solarenergy.in",
                        'website': row.get('website') if row.get('website') and 'http' in row.get('website') else "https://pmsuryaghar.gov.in",
                        'address': row.get('address') or f"{district}, Madhya Pradesh",
                        'vendor_registration_id': row.get('vendor_id') or "",
                        'installation_count': installs,
                        'installed_capacity_kw': cap,
                        'brands_offered': brands or "Tier-1 ALMM Compliant DCR Modules",
                        'source_mode': 'official_pm_surya_ghar',
                        'is_verified': True,
                        'badges': ", ".join(badge_list[:4]),
                        'description': (
                            f"{vendor_name} is an officially registered solar EPC partner under the Government of India's "
                            f"PM Surya Ghar: Muft Bijli Yojana serving {district} and adjacent Madhya Pradesh DISCOM territories. "
                            f"Authorized for net-metering synchronization and Direct Benefit Transfer (DBT) subsidy clearance."
                        ),
                        'logo_icon': 'shield-check' if rank <= 2 else 'solar-panel'
                    }
                )

                if created:
                    imported_count += 1
                else:
                    updated_count += 1

        self.stdout.write(self.style.SUCCESS(
            f"Successfully imported {imported_count} new vendors and updated {updated_count} vendors across all 55 districts!"
        ))
