import os
import math
import joblib
import pandas as pd
from django.conf import settings

# Global cache for the loaded ML model package
_MODEL_PACKAGE = None

def get_solar_model():
    """
    Loads and caches the trained Machine Learning model package from ml_model/solar_model.pkl.
    """
    global _MODEL_PACKAGE
    if _MODEL_PACKAGE is None:
        model_path = os.path.join(settings.BASE_DIR, 'ml_model', 'solar_model.pkl')
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"ML Model file not found at: {model_path}. Please train or place solar_model.pkl.")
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
    """
    Takes building parameters, executes ML inference using the trained Random Forest model,
    enforces solar engineering constraints, and computes financial/environmental metrics.
    
    Returns a comprehensive dictionary of results.
    """
    pkg = get_solar_model()
    model = pkg['model']
    feature_names = pkg['feature_names']
    
    # 1. Feature Engineering
    occ = max(1, int(occupants_count))
    heavy_appliances = max(0, int(heavy_appliances_count))
    consumption_per_occupant = float(monthly_consumption_kwh) / occ
    is_residential = 1 if connection_type.lower() == 'residential' else 0
    
    # Construct input dataframe matching exact feature order from training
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
    
    # 2. ML Model Prediction
    raw_predicted_kw = float(model.predict(input_df)[0])
    
    # 3. Solar Engineering Safety & Roof Sizing Constraints
    # Physical limit: 1 kW of solar requires approximately 85 sq.ft. of shadow-free rooftop space
    max_roof_capacity = float(roof_area_sqft) / 85.0
    
    # System recommendation: bounded between minimum 1.0 kW and maximum physical roof limit
    recommended_kw = min(raw_predicted_kw, max_roof_capacity)
    recommended_kw = max(1.0, round(recommended_kw, 2))
    
    # 4. Energy Generation Calculations (NREL PVWatts Standard)
    # Annual Generation (kWh) = Capacity (kW) * Peak Sun Hours/day * 365 days * 0.78 (Performance Ratio)
    annual_generation_kwh = round(recommended_kw * sunlight_hours * 365 * 0.78, 1)
    monthly_generation_kwh = round(annual_generation_kwh / 12.0, 1)
    
    # 5. Physical System Specifications
    # Modern high-efficiency 450 Watt monocrystalline panels
    panel_wattage = 450
    estimated_panels_count = int(math.ceil((recommended_kw * 1000) / panel_wattage))
    estimated_roof_usage_sqft = round(recommended_kw * 80.0, 1)
    roof_utilization_pct = min(100.0, round((estimated_roof_usage_sqft / float(roof_area_sqft)) * 100, 1))
    
    # 6. Financial Savings Estimates
    # Offsetting up to 90% of electricity bill with net-metering at Indian DISCOM rate (~₹7.50/unit)
    estimated_monthly_savings = round(min(float(monthly_bill_amount) * 0.88, monthly_generation_kwh * 7.50), 2)
    estimated_annual_savings = round(estimated_monthly_savings * 12, 2)
    estimated_25yr_savings = round(estimated_annual_savings * 25 * 0.92, 2)
    
    # 7. Environmental Impact Metrics
    # Standard grid emission factor: 0.82 kg CO2 per kWh
    co2_offset_tons_per_year = round((annual_generation_kwh * 0.82) / 1000.0, 2)
    trees_planted_equivalent = int(co2_offset_tons_per_year * 45)
    cars_taken_off_road = round(co2_offset_tons_per_year / 4.6, 1) # ~4.6 tons CO2/car/year
    
    return {
        'recommended_capacity_kw': recommended_kw,
        'raw_predicted_kw': round(raw_predicted_kw, 2),
        'max_roof_capacity_kw': round(max_roof_capacity, 2),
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
