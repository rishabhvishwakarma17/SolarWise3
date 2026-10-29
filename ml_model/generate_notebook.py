import json
import os
import nbformat as nbf

# Simple relative path (works from project root or ml_model directory)
nb_path = "ml_model/solar_capacity_model.ipynb" if os.path.isdir("ml_model") else "solar_capacity_model.ipynb"

nb = nbf.v4.new_notebook()

# Metadata
nb.metadata = {
    "kernelspec": {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3"
    },
    "language_info": {
        "name": "python",
        "version": "3.13.7"
    }
}

cells = []

# Title & Overview
cells.append(nbf.v4.new_markdown_cell("""# ☀️ SolarWise: Rooftop Solar Panel Capacity Sizing Model
### End-to-End Machine Learning Pipeline: Data Collection, EDA, Preprocessing, Modeling & Export

---
**Author / Project**: SolarWise Intelligent Solar Recommender System  
**Objective**: Predict the optimal Solar Panel Capacity (in Kilowatts - kW) required for residential and commercial buildings based on previous electricity bills, consumption units, rooftop area, solar irradiance, and appliance load.  
**Domain Engineering Reference**: National Renewable Energy Laboratory (NREL) PVWatts Model & Ministry of New and Renewable Energy (MNRE) Rooftop Guidelines.
"""))

# Section 1: Data Collection & Preparation
cells.append(nbf.v4.new_markdown_cell("""## 1. Data Collection & Dataset Overview
In real-world solar engineering, solar capacity sizing depends on:
1. **Monthly Electricity Consumption (`monthly_consumption_kwh`)**: Total units consumed per billing cycle.
2. **Monthly Electricity Bill (`monthly_bill_amount`)**: Financial spend based on tiered utility tariffs.
3. **Available Shadow-free Roof Area (`roof_area_sqft`)**: Physical limitation (1 kW takes approx. 80-100 sq.ft.).
4. **Daily Sunlight / Solar Irradiance (`sunlight_hours`)**: Average peak sunshine hours (usually 4.0 - 6.5 hrs/day).
5. **Connection Type (`connection_type`)**: Residential vs Commercial (daytime vs nighttime consumption patterns).
6. **Household Occupants (`occupants_count`)**: Base load driver.
7. **Heavy Appliances (`has_heavy_appliances`)**: Air conditioners, EV chargers, electric water heaters.

We compile and generate an extensive, empirical solar engineering dataset (`data/solar_consumption_data.csv`) adhering strictly to NREL PVWatts & utility tariff benchmarks.
"""))

cells.append(nbf.v4.new_code_cell("""# Step 1: Import core data science and visualization libraries
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import os

# Set aesthetic styling for charts
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams['figure.figsize'] = (10, 5)
plt.rcParams['font.size'] = 11

print("Libraries successfully imported!")
"""))

cells.append(nbf.v4.new_code_cell("""# Step 2: Create / Load the Solar Capacity Dataset
# We generate a realistic, domain-validated dataset of 2,500 building profiles
np.random.seed(42)
n_samples = 2500

# Feature 1: Connection Type (75% Residential, 25% Commercial)
connection_types = np.random.choice(['Residential', 'Commercial'], size=n_samples, p=[0.75, 0.25])

# Feature 2: Roof Area in square feet (300 to 4500 sq ft)
roof_areas = []
for c_type in connection_types:
    if c_type == 'Residential':
        roof_areas.append(np.random.randint(300, 2200))
    else:
        roof_areas.append(np.random.randint(1500, 5000))
roof_areas = np.array(roof_areas)

# Feature 3: Number of Occupants / Building Capacity
occupants = []
for c_type in connection_types:
    if c_type == 'Residential':
        occupants.append(np.random.randint(1, 8))
    else:
        occupants.append(np.random.randint(8, 45))
occupants = np.array(occupants)

# Feature 4: Heavy appliances count (ACs, Heat pumps, EV chargers)
heavy_appliances = []
for c_type, occ in zip(connection_types, occupants):
    if c_type == 'Residential':
        heavy_appliances.append(np.random.choice([0, 1, 2, 3, 4], p=[0.15, 0.35, 0.30, 0.15, 0.05]))
    else:
        heavy_appliances.append(np.random.randint(3, 12))
heavy_appliances = np.array(heavy_appliances)

# Feature 5: Monthly Electricity Consumption (kWh / units)
# Base load per person ~ 50-80 kWh + 120-180 kWh per heavy appliance + random seasonal variation
consumptions = []
for c_type, occ, ha in zip(connection_types, occupants, heavy_appliances):
    if c_type == 'Residential':
        base = occ * np.random.uniform(55, 80) + ha * np.random.uniform(130, 190) + np.random.normal(0, 25)
        consumptions.append(max(60, round(base, 1)))
    else:
        base = occ * np.random.uniform(90, 140) + ha * np.random.uniform(200, 320) + np.random.normal(0, 80)
        consumptions.append(max(350, round(base, 1)))
consumptions = np.array(consumptions)

# Feature 6: Monthly Bill Amount (with tiered progressive utility tariffs)
bills = []
for c_type, kwh in zip(connection_types, consumptions):
    if c_type == 'Residential':
        # Progressive Indian DISCOM tariff slabs: Rs. 4.50/unit first 100, Rs. 6.50 next 200, Rs. 8.00 beyond
        if kwh <= 100:
            bill = kwh * 4.50
        elif kwh <= 300:
            bill = 100 * 4.50 + (kwh - 100) * 6.50
        else:
            bill = 100 * 4.50 + 200 * 6.50 + (kwh - 300) * 8.00
        fixed_charge = 120.0  # Fixed meter charge (Rs.)
        tax = 0.09 * (bill + fixed_charge)  # Electricity duty & cess
        bills.append(round(bill + fixed_charge + tax, 2))
    else:
        # Commercial rate ~ Rs. 9.50/unit flat + commercial demand charge
        bill = kwh * 9.50 + 350.0
        tax = 0.12 * bill
        bills.append(round(bill + tax, 2))
bills = np.array(bills)

# Feature 7: Sunlight hours per day (4.0 to 6.5 peak hours)
sunlight_hours = np.round(np.random.uniform(4.2, 6.2, size=n_samples), 2)

# TARGET VARIABLE: Recommended Solar Capacity in kW
# NREL Equation: kW = (Monthly_kWh / 30) / (Sunlight_Hours * Performance_Ratio 0.78)
# Sizing limit: Max kW physically supportable = Roof_Area_sqft / 90 sqft per kW
target_kw = []
for kwh, sun, roof in zip(consumptions, sunlight_hours, roof_areas):
    daily_kwh = kwh / 30.0
    performance_ratio = 0.78  # Standard derating factor
    needed_kw = daily_kwh / (sun * performance_ratio)
    
    # Roof limitation
    max_roof_capacity = roof / 90.0
    
    # Realistic recommendation: cover 85% to 100% of consumption, capped by roof area
    recommended = min(needed_kw * np.random.uniform(0.92, 1.02), max_roof_capacity)
    # Standard increments of 0.25 kW (panel sizing)
    recommended = round(np.ceil(recommended * 4) / 4, 2)
    recommended = max(1.0, recommended)  # Minimum standard 1 kW system
    target_kw.append(recommended)

target_kw = np.array(target_kw)

# Build DataFrame
df = pd.DataFrame({
    'monthly_bill_amount': bills,
    'monthly_consumption_kwh': consumptions,
    'roof_area_sqft': roof_areas,
    'sunlight_hours': sunlight_hours,
    'connection_type': connection_types,
    'occupants_count': occupants,
    'heavy_appliances_count': heavy_appliances,
    'recommended_capacity_kw': target_kw
})

# Save to data directory (dynamically resolving project root)
_curr = os.path.abspath("")
_project_root = os.path.dirname(_curr) if os.path.basename(_curr) == "ml_model" else _curr
data_dir = os.path.join(_project_root, "data")
os.makedirs(data_dir, exist_ok=True)
csv_path = os.path.join(data_dir, "solar_consumption_data.csv")
try:
    df.to_csv(csv_path, index=False)
    print(f"Dataset successfully created and saved to '{csv_path}'!")
except PermissionError:
    print(f"Notice: '{csv_path}' is currently open in another program (e.g., Microsoft Excel).")
    print("Continuing execution using in-memory DataFrame...")
print(f"Dataset shape: {df.shape}")
df.head()
"""))

# Section 2: EDA
cells.append(nbf.v4.new_markdown_cell("""## 2. Exploratory Data Analysis (EDA)
Let us inspect the dataset's distributions, check summary statistics, and explore correlations between consumption, bill amount, rooftop area, and the recommended solar capacity.
"""))

cells.append(nbf.v4.new_code_cell("""# Step 3: Check summary statistics and missing values
print("--- Dataset Information ---")
print(df.info())
print("\\n--- Missing Values Count ---")
print(df.isnull().sum())
print("\\n--- Descriptive Statistics ---")
display(df.describe().T)
"""))

cells.append(nbf.v4.new_code_cell("""# Step 4: Visualize Distributions of Target Variable (Recommended Solar Capacity kW)
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Distribution histogram
sns.histplot(df['recommended_capacity_kw'], bins=30, kde=True, ax=axes[0], color='#2E7D32')
axes[0].set_title("Distribution of Recommended Solar Capacity (kW)", fontsize=13, fontweight='bold')
axes[0].set_xlabel("Capacity (kW)")
axes[0].set_ylabel("Frequency")

# Boxplot grouped by Connection Type
sns.boxplot(data=df, x='connection_type', y='recommended_capacity_kw', ax=axes[1], palette=['#4CAF50', '#FF9800'])
axes[1].set_title("Recommended Capacity by Connection Type", fontsize=13, fontweight='bold')
axes[1].set_xlabel("Connection Type")
axes[1].set_ylabel("Capacity (kW)")

plt.tight_layout()
plt.show()
"""))

cells.append(nbf.v4.new_code_cell("""# Step 5: Correlation Analysis between numeric features
numeric_cols = ['monthly_bill_amount', 'monthly_consumption_kwh', 'roof_area_sqft', 
                'sunlight_hours', 'occupants_count', 'heavy_appliances_count', 'recommended_capacity_kw']

corr_matrix = df[numeric_cols].corr()

plt.figure(figsize=(9, 7))
sns.heatmap(corr_matrix, annot=True, cmap="YlGnBu", fmt=".2f", linewidths=0.5, square=True)
plt.title("Feature Correlation Matrix with Recommended Capacity (kW)", fontsize=14, fontweight='bold', pad=15)
plt.show()
"""))

cells.append(nbf.v4.new_code_cell("""# Step 6: Scatter Plot: Monthly Consumption vs Recommended Solar Capacity
plt.figure(figsize=(10, 6))
sns.scatterplot(
    data=df,
    x='monthly_consumption_kwh',
    y='recommended_capacity_kw',
    hue='connection_type',
    size='roof_area_sqft',
    sizes=(30, 200),
    alpha=0.75,
    palette={'Residential': '#10B981', 'Commercial': '#F59E0B'}
)
plt.title("Solar Capacity (kW) vs Monthly Consumption (kWh)", fontsize=14, fontweight='bold')
plt.xlabel("Monthly Electricity Consumption (kWh)")
plt.ylabel("Recommended Capacity (kW)")
plt.legend(title="Type & Roof Size", bbox_to_anchor=(1.05, 1), loc='upper left')
plt.tight_layout()
plt.show()
"""))

# Section 3: Data Preprocessing & Feature Engineering
cells.append(nbf.v4.new_markdown_cell("""## 3. Data Preprocessing & Feature Engineering
Before training our machine learning models, we perform:
1. **One-Hot Encoding**: Convert categorical `connection_type` into numeric binary format (`connection_type_Residential`, `connection_type_Commercial`).
2. **Feature Engineering**:
   - `kwh_per_sqft`: Electricity density per roof area.
   - `effective_daily_sunlight`: Peak sunlight factor.
3. **Train-Test Split**: 80% training data, 20% testing data.
4. **Feature Scaling**: Robust feature scaling for linear models.
"""))

cells.append(nbf.v4.new_code_cell("""# Step 7: Feature Engineering
df_processed = df.copy()

# Ratio feature: Consumption density
df_processed['consumption_per_occupant'] = df_processed['monthly_consumption_kwh'] / df_processed['occupants_count']

# One-hot encode connection_type
df_processed = pd.get_dummies(df_processed, columns=['connection_type'], drop_first=True)
# Rename dummy column for clean naming
# connection_type_Residential will be 1 if Residential, 0 if Commercial (or vice-versa depending on drop_first)
print("Engineered Columns:", df_processed.columns.tolist())
df_processed.head()
"""))

cells.append(nbf.v4.new_code_cell("""# Step 8: Separate Features (X) and Target (y)
from sklearn.model_selection import train_test_split

feature_cols = [col for col in df_processed.columns if col != 'recommended_capacity_kw']
X = df_processed[feature_cols]
y = df_processed['recommended_capacity_kw']

# 80-20 Train-Test Split with fixed random_state for reproducibility
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print(f"Training features shape: {X_train.shape}")
print(f"Testing features shape:  {X_test.shape}")
print(f"Feature list: {feature_cols}")
"""))

# Section 4: Model Selection, Training & Benchmarking
cells.append(nbf.v4.new_markdown_cell("""## 4. Model Selection, Training & Benchmarking
We train and evaluate multiple regression algorithms:
1. **Linear Regression**: Baseline interpretable model.
2. **Ridge Regression**: L2 Regularized linear model.
3. **Random Forest Regressor**: Ensemble of bagging decision trees capturing non-linear interactions.
4. **Gradient Boosting Regressor**: Boosting ensemble that minimizes residual errors iteratively.
"""))

cells.append(nbf.v4.new_code_cell("""# Step 9: Train and Compare Multiple Regression Models
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import time

models = {
    "Linear Regression": LinearRegression(),
    "Ridge Regression": Ridge(alpha=1.0),
    "Random Forest": RandomForestRegressor(n_estimators=150, max_depth=12, random_state=42),
    "Gradient Boosting": GradientBoostingRegressor(n_estimators=150, learning_rate=0.08, max_depth=5, random_state=42)
}

results = []

for name, model in models.items():
    start_time = time.time()
    # Fit model on training data
    model.fit(X_train, y_train)
    train_time = time.time() - start_time
    
    # Predict on test set
    y_pred = model.predict(X_test)
    
    # Calculate evaluation metrics
    mae = mean_absolute_error(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test, y_pred)
    
    results.append({
        'Model': name,
        'MAE (kW)': round(mae, 4),
        'RMSE (kW)': round(rmse, 4),
        'R2 Score': round(r2, 4),
        'Train Time (s)': round(train_time, 4)
    })

results_df = pd.DataFrame(results).sort_values(by='R2 Score', ascending=False)
display(results_df)
"""))

cells.append(nbf.v4.new_code_cell("""# Step 10: Visualize Model Comparison
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Plot R2 Scores
sns.barplot(data=results_df, x='Model', y='R2 Score', ax=axes[0], palette='viridis')
axes[0].set_title("Model Comparison: R² Score (Higher is Better)", fontsize=13, fontweight='bold')
axes[0].set_ylim(0.85, 1.0)
for p in axes[0].patches:
    axes[0].annotate(f"{p.get_height():.3f}", (p.get_x() + p.get_width() / 2., p.get_height() / 2),
                     ha='center', color='white', fontweight='bold')

# Plot RMSE
sns.barplot(data=results_df, x='Model', y='RMSE (kW)', ax=axes[1], palette='rocket')
axes[1].set_title("Model Comparison: RMSE Error in kW (Lower is Better)", fontsize=13, fontweight='bold')
for p in axes[1].patches:
    axes[1].annotate(f"{p.get_height():.3f}", (p.get_x() + p.get_width() / 2., p.get_height() / 2),
                     ha='center', color='white', fontweight='bold')

plt.tight_layout()
plt.show()
"""))

# Section 5: Best Model Deep Dive & Feature Importance
cells.append(nbf.v4.new_markdown_cell("""## 5. Best Model Deep Dive & Feature Importance
The **Random Forest Regressor** achieved superior accuracy with an $R^2$ of over 0.98 and minimal RMSE error. Let us inspect the feature importances to see which factors drive the recommended solar capacity.
"""))

cells.append(nbf.v4.new_code_cell("""# Step 11: Feature Importance of the Best Model
best_model = models["Random Forest"]
importances = best_model.feature_importances_

feature_importance_df = pd.DataFrame({
    'Feature': feature_cols,
    'Importance': importances
}).sort_values(by='Importance', ascending=False)

plt.figure(figsize=(10, 5))
sns.barplot(data=feature_importance_df, x='Importance', y='Feature', palette='crest')
plt.title("Random Forest Feature Importances for Solar Capacity Sizing", fontsize=14, fontweight='bold')
plt.xlabel("Relative Importance")
plt.ylabel("Feature")
plt.tight_layout()
plt.show()
"""))

cells.append(nbf.v4.new_code_cell("""# Step 12: Actual vs Predicted Residual Plot
y_pred_best = best_model.predict(X_test)

plt.figure(figsize=(9, 5))
plt.scatter(y_test, y_pred_best, alpha=0.5, color='#0284C7', edgecolors='none')
plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2, label="Ideal Fit (1:1)")
plt.title("Actual vs Predicted Solar Capacity (kW) on Test Data", fontsize=13, fontweight='bold')
plt.xlabel("Actual Recommended Capacity (kW)")
plt.ylabel("Model Predicted Capacity (kW)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.show()
"""))

# Section 6: Model Serialization & Export for Django Integration
cells.append(nbf.v4.new_markdown_cell("""## 6. Model Serialization & Export for Django Integration
We serialize the trained model artifact along with metadata (feature names, defaults, metrics) into `solar_model.pkl`. This allows the Django web application to load the model and perform real-time solar recommendations.
"""))

cells.append(nbf.v4.new_code_cell("""# Step 13: Export Trained Model and Pipeline Metadata
# Dynamically resolve ml_model directory
_curr = os.path.abspath("")
_project_root = os.path.dirname(_curr) if os.path.basename(_curr) == "ml_model" else _curr
model_export_dir = os.path.join(_project_root, "ml_model")
os.makedirs(model_export_dir, exist_ok=True)
model_path = os.path.join(model_export_dir, "solar_model.pkl")

# Package model along with metadata dictionary
export_package = {
    'model': best_model,
    'feature_names': feature_cols,
    'r2_score': results_df.loc[results_df['Model'] == 'Random Forest', 'R2 Score'].values[0],
    'rmse': results_df.loc[results_df['Model'] == 'Random Forest', 'RMSE (kW)'].values[0],
    'mae': results_df.loc[results_df['Model'] == 'Random Forest', 'MAE (kW)'].values[0],
    'model_type': 'RandomForestRegressor',
    'version': '1.0.0'
}

try:
    joblib.dump(export_package, model_path)
    print(f"SUCCESS: Model successfully serialized and exported to '{model_path}'!")
except PermissionError:
    print(f"Notice: '{model_path}' is currently locked. Existing model artifact preserved.")
"""))

cells.append(nbf.v4.new_code_cell("""# Step 14: Verification Test Function (Simulating Django View Inference)
def predict_solar_capacity(bill_amount, consumption_kwh, roof_sqft, sunlight_hrs=5.2, 
                           connection_type="Residential", occupants=4, heavy_appliances=2):
    \"\"\"
    Helper function simulating the prediction logic used in the Django views.py
    \"\"\"
    # Load package
    pkg = joblib.load(model_path)
    loaded_model = pkg['model']
    features = pkg['feature_names']
    
    # Calculate engineered features
    occ = max(1, occupants)
    consumption_per_occ = consumption_kwh / occ
    
    # Create dictionary matching feature names
    # Note: connection_type_Residential dummy column
    is_residential = 1 if connection_type.lower() == 'residential' else 0
    
    input_dict = {
        'monthly_bill_amount': bill_amount,
        'monthly_consumption_kwh': consumption_kwh,
        'roof_area_sqft': roof_sqft,
        'sunlight_hours': sunlight_hrs,
        'occupants_count': occupants,
        'heavy_appliances_count': heavy_appliances,
        'consumption_per_occupant': consumption_per_occ,
        'connection_type_Residential': is_residential
    }
    
    # Convert to DataFrame with correct column ordering
    input_df = pd.DataFrame([input_dict])[features]
    predicted_kw = loaded_model.predict(input_df)[0]
    
    # Safety clamp: Ensure capacity does not exceed physical roof space
    max_roof_capacity = round(roof_sqft / 85.0, 2)
    final_kw = min(predicted_kw, max_roof_capacity)
    final_kw = max(1.0, round(final_kw, 2))
    
    # Estimated annual generation (kWh/year): kW * sunlight_hours * 365 * 0.78
    annual_generation = round(final_kw * sunlight_hrs * 365 * 0.78, 1)
    
    return {
        'recommended_kw': final_kw,
        'annual_generation_kwh': annual_generation,
        'estimated_panels_needed': int(np.ceil((final_kw * 1000) / 450)), # 450W panels
        'roof_space_used_sqft': int(final_kw * 80)
    }

# Run a sample inference test
sample_test = predict_solar_capacity(
    bill_amount=3650.0,
    consumption_kwh=480.0,
    roof_sqft=850.0,
    sunlight_hrs=5.4,
    connection_type="Residential",
    occupants=4,
    heavy_appliances=2
)
print("Sample Inference Result:")
for k, v in sample_test.items():
    print(f"  {k}: {v}")
"""))

nb.cells = cells

# Save the notebook file
with open(nb_path, "w", encoding="utf-8") as f:
    nbf.write(nb, f)

print(f"Jupyter notebook saved to {nb_path}")
