from django.test import TestCase
from vendors.models import Vendor

class VendorModelTest(TestCase):
    def test_vendor_creation(self):
        # Basic vendor creation check
        vendor = Vendor.objects.create(
            name="Apex Solar",
            company_name="Apex Solar Ltd",
            tagline="Top solar solutions",
            base_cost_per_kw=55000.0
        )
        self.assertEqual(str(vendor), f"{vendor.name} ({vendor.rating}★ | ₹55,000/kW)")
