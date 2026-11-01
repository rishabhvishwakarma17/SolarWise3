from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from calculator.models import SolarCalculation
from calculator.ml_service import predict_solar_system
from vendors.models import Vendor, QuoteRequest
import os

# Unit tests: ML inference, views, aur bill OCR parser check karne ke liye
class SolarCalculatorTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='TestPassword123!'
        )
        self.vendor = Vendor.objects.create(
            name='Test Solar Corp',
            company_name='Test Solar Energy India Ltd',
            tagline='Best Solar Installers',
            rating=4.9,
            reviews_count=100,
            base_cost_per_kw=55000.0,
            installation_days=10,
            tier='Gold',
            is_verified=True
        )

    def test_ml_prediction_service(self):
        # Testing ML model prediction output
        result = predict_solar_system(
            monthly_bill_amount=3500.0,
            monthly_consumption_kwh=500.0,
            roof_area_sqft=900.0,
            sunlight_hours=5.2,
            connection_type="Residential",
            occupants_count=4,
            heavy_appliances_count=2
        )
        self.assertIn('recommended_capacity_kw', result)
        self.assertGreater(result['recommended_capacity_kw'], 0)
        self.assertGreater(result['annual_generation_kwh'], 0)
        self.assertGreater(result['estimated_panels_count'], 0)
        self.assertGreater(result['estimated_monthly_savings'], 0)
        self.assertTrue(result['is_feasible'])

    def test_unfeasible_rooftop_and_bill(self):
        # Test tiny roof space (10 sq ft) and low bill (120 Rs)
        result = predict_solar_system(
            monthly_bill_amount=120.0,
            monthly_consumption_kwh=25.0,
            roof_area_sqft=10.0,
            sunlight_hours=5.2,
            connection_type="Residential",
            occupants_count=1,
            heavy_appliances_count=0
        )
        self.assertFalse(result['is_feasible'])
        self.assertEqual(result['recommended_capacity_kw'], 0.0)

    def test_home_view(self):
        # Homepage load hone ka test
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "SolarWise")

    def test_calculator_get_and_post(self):
        # Form submit karne aur result page verify karne ka test
        response = self.client.get(reverse('solar_estimate'))
        self.assertEqual(response.status_code, 200)

        post_data = {
            'monthly_bill_amount': 3200.0,
            'monthly_consumption_kwh': 480.0,
            'roof_area_sqft': 850.0,
            'sunlight_hours': 5.2,
            'connection_type': 'Residential',
            'occupants_count': 4,
            'heavy_appliances_count': 2
        }
        response = self.client.post(reverse('solar_estimate'), post_data)
        self.assertEqual(response.status_code, 302)
        
        calc = SolarCalculation.objects.first()
        self.assertIsNotNone(calc)
        self.assertEqual(calc.monthly_consumption_kwh, 480.0)
        self.assertGreater(calc.recommended_capacity_kw, 0)

        result_url = reverse('calculation_result', kwargs={'calculation_id': calc.id})
        res_page = self.client.get(result_url)
        self.assertEqual(res_page.status_code, 200)
        self.assertContains(res_page, "Recommended System")
        self.assertContains(res_page, "Test Solar Corp")

    def test_quote_request_creation(self):
        # Vendor quote request creation test
        calc = SolarCalculation.objects.create(
            monthly_bill_amount=3500.0,
            monthly_consumption_kwh=500.0,
            roof_area_sqft=900.0,
            recommended_capacity_kw=4.5,
            annual_generation_kwh=6500.0,
            estimated_panels_count=10,
            estimated_roof_usage_sqft=360.0,
            estimated_monthly_savings=3080.0,
            co2_offset_tons_per_year=5.3,
            trees_planted_equivalent=230
        )

        quote_data = {
            'vendor': self.vendor.id,
            'calculation': calc.id,
            'system_size_kw': 4.5,
            'estimated_total_cost': 247500.0,
            'customer_name': 'Test User',
            'customer_email': 'testuser@example.com',
            'customer_phone': '+91 98765 43210',
            'installation_address': '123 Solar Marg, New Delhi',
            'notes': 'Please call in afternoon.'
        }
        response = self.client.post(reverse('request_quote'), quote_data)
        self.assertEqual(response.status_code, 302)

        quote = QuoteRequest.objects.first()
        self.assertIsNotNone(quote)
        self.assertEqual(quote.vendor, self.vendor)
        self.assertEqual(quote.system_size_kw, 4.5)

    def test_pdf_bill_parsing(self):
        # Sample PDF bill parsing test
        from calculator.bill_parser import parse_electricity_bill
        pdf_path = os.path.join('media', 'bills', 'sample_electricity_bill.pdf')
        if os.path.exists(pdf_path):
            with open(pdf_path, 'rb') as f:
                res = parse_electricity_bill(f)
            self.assertTrue(res['success'])
            self.assertEqual(res['consumption_kwh'], 540.0)
            self.assertEqual(res['bill_amount'], 4390.0)
            self.assertFalse(res['is_auto_estimated'])

    def test_image_bill_parsing(self):
        # Image bill OCR test
        from calculator.bill_parser import parse_electricity_bill
        img_path = os.path.join('media', 'bills', 'user_sample_bill.jpg')
        if os.path.exists(img_path):
            with open(img_path, 'rb') as f:
                res = parse_electricity_bill(f)
            self.assertTrue(res['success'])
            self.assertEqual(res['consumption_kwh'], 350.0)
            self.assertEqual(res['bill_amount'], 2146.0)
            self.assertFalse(res['is_auto_estimated'])

    def test_non_bill_rejection(self):
        # Non-bill image rejection test
        from calculator.bill_parser import parse_electricity_bill
        img_path = os.path.join('media', 'bills', 'non_bill_sample.jpg')
        if os.path.exists(img_path):
            with open(img_path, 'rb') as f:
                res = parse_electricity_bill(f)
            self.assertFalse(res['success'])
            self.assertFalse(res['is_valid_bill'])
            self.assertIn("does not appear to be an electricity bill", res['message'])
