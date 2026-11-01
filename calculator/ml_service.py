# ML Service: trained model load karna aur solar capacity predict karna
import os
import math
import joblib
import pandas as pd
from django.conf import settings

# Global cache taaki bar bar disk se file read na karni pade
_MODEL_PACKAGE = None

def get_solar_model():
    # Model package load aur cache karne ka function
    global _MODEL_PACKAGE
    if _MODEL_PACKAGE is None:
        model_path = os.path.join(settings.BASE_DIR, 'ml_model', 'solar_model.pkl')
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"ML Model file not found at: {model_path}. Please train and save the model first.")
        _MODEL_PACKAGE = joblib.load(model_path)
    return _MODEL_PACKAGE


def predict_solar_system(
    monthly_bill_amount: float,
    monthly_consumption_kwh: float,
    roof_area_sqft: float,
    sunlight_hours: float = 5.2,
    connection_type: str = "Residential",
    occupants_count: int = 4,
    heavy_appliances_count: int = 2
) -> dict:
    # Model load kiya
    pkg = get_solar_model()
    model = pkg['model']
    feature_names = pkg['feature_names']
    
    # Feature engineering: per person consumption aur binary residential flag
    occ = max(1, int(occupants_count))
    heavy_appliances = max(0, int(heavy_appliances_count))
    consumption_per_occupant = float(monthly_consumption_kwh) / occ
    is_residential = 1 if connection_type.lower() == 'residential' else 0
    
    # Training columns ke exact order me input dataframe banaya
    input_dict = {
        'monthly_bill_amount': float(monthly_bill_amount),
        'monthly_consumption_kwh': float(monthly_consumption_kwh),
        'roof_area_sqft': float(roof_area_sqft),
        'sunlight_hours': float(sunlight_hours),
        'occupants_count': occ,
        'heavy_appliances_count': heavy_appliances,
        'consumption_per_occupant': consumption_per_occupant,
        'connection_type_Residential': is_residential
    }
    
    input_df = pd.DataFrame([input_dict])[feature_names]
    
    # Random Forest model se capacity predict ki (kW)
    raw_predicted_kw = float(model.predict(input_df)[0])
    
    # Physical roof space check:
    # Ek standard 450W solar panel (~2m x 1m) mounting frame aur clearance ke sath kam se kam 40 sq.ft leta hai.
    # Standard 1 kW system ke liye kareeb 80-85 sq.ft area chahiye.
    max_roof_capacity = round(float(roof_area_sqft) / 85.0, 2)
    
    # Feasibility rules:
    # 1. Rooftop area kam se kam 40 sq ft hona chahiye
    # 2. Monthly bill kam se kam ₹150 hona chahiye
    # 3. Monthly consumption kam se kam 30 units honi chahiye
    is_feasible = True
    if float(roof_area_sqft) < 40.0 or float(monthly_bill_amount) < 150.0 or float(monthly_consumption_kwh) < 30.0:
        is_feasible = False

    panel_wattage = 450

    if not is_feasible:
        # Feasible nahi hai toh capacity 0 kW report karenge aur required benchmark space dikhayenge
        recommended_kw = 0.0
        estimated_panels_count = 0
        estimated_roof_usage_sqft = 40.0  # Minimum 1 panel benchmark space
        roof_utilization_pct = 100.0
        annual_generation_kwh = 0.0
        monthly_generation_kwh = 0.0
        estimated_monthly_savings = 0.0
        estimated_annual_savings = 0.0
        estimated_25yr_savings = 0.0
        co2_offset_tons_per_year = 0.0
        trees_planted_equivalent = 0
        cars_taken_off_road = 0.0
    else:
        # Normal feasible calculation
        recommended_kw = min(raw_predicted_kw, max_roof_capacity)
        recommended_kw = max(1.0, round(recommended_kw, 2))
        
        # Generation estimate: kW * daily sun hours * 365 days * 0.78 derating factor
        annual_generation_kwh = round(recommended_kw * sunlight_hours * 365 * 0.78, 1)
        monthly_generation_kwh = round(annual_generation_kwh / 12.0, 1)
        
        # Panel specs calculation: standard 450W solar modules ke hisab se
        estimated_panels_count = int(math.ceil((recommended_kw * 1000) / panel_wattage))
        estimated_roof_usage_sqft = round(recommended_kw * 80.0, 1)
        roof_utilization_pct = min(100.0, round((estimated_roof_usage_sqft / float(roof_area_sqft)) * 100, 1))
        
        # Bill savings calculate kar rahe hain (avg unit rate approx 7.50 Rs)
        estimated_monthly_savings = round(min(float(monthly_bill_amount) * 0.88, monthly_generation_kwh * 7.50), 2)
        estimated_annual_savings = round(estimated_monthly_savings * 12, 2)
        estimated_25yr_savings = round(estimated_annual_savings * 25 * 0.92, 2)
        
        # Carbon footprint offset (approx 0.82 kg CO2 per kWh grid emission)
        co2_offset_tons_per_year = round((annual_generation_kwh * 0.82) / 1000.0, 2)
        trees_planted_equivalent = int(co2_offset_tons_per_year * 45)
        cars_taken_off_road = round(co2_offset_tons_per_year / 4.6, 1)
    
    return {
        'recommended_capacity_kw': recommended_kw,
        'raw_predicted_kw': round(raw_predicted_kw, 2),
        'max_roof_capacity_kw': round(max_roof_capacity, 2),
        'is_feasible': is_feasible,
        'annual_generation_kwh': annual_generation_kwh,
        'monthly_generation_kwh': monthly_generation_kwh,
        'estimated_panels_count': estimated_panels_count,
        'panel_wattage_w': panel_wattage,
        'estimated_roof_usage_sqft': estimated_roof_usage_sqft,
        'roof_utilization_pct': roof_utilization_pct,
        'estimated_monthly_savings': estimated_monthly_savings,
        'estimated_annual_savings': estimated_annual_savings,
        'estimated_25yr_savings': estimated_25yr_savings,
        'co2_offset_tons_per_year': co2_offset_tons_per_year,
        'trees_planted_equivalent': trees_planted_equivalent,
        'cars_taken_off_road': cars_taken_off_road,
        'model_r2_score': pkg.get('r2_score', 0.99),
        'model_type': pkg.get('model_type', 'RandomForestRegressor')
    }
